import datetime

from odoo import fields, models
from odoo.exceptions import UserError
from datetime import datetime


import xlrd
import tempfile
import binascii
import pyodbc
import pandas as pd


class ImportAcessWiz(models.TransientModel):
    _name = 'import.access.wiz'

    import_file = fields.Binary('Upload File')
    filename = fields.Char('Filename')

    reporting_id = fields.Many2one('dms.access.db', 'Uploading Access DB')

    def import_data(self):
        try:
            fp = tempfile.NamedTemporaryFile(delete=False, suffix=".mdb")
            fp.write(binascii.a2b_base64(self.import_file))
            fp.seek(0)
            fp.close()
        except:
            raise UserError("Invalid File")

        conn_str = (
            r"DRIVER={Microsoft Access Driver (*.mdb, *.accdb)};DBQ="+fp.name+";"
        )
        try:
            conn = pyodbc.connect(conn_str)
            patients = conn.cursor()
            infants = conn.cursor()
            appointments = conn.cursor()
            visits = conn.cursor()
            statuses = conn.cursor()
            tests = conn.cursor()
            facility = conn.cursor()

            patients.execute("SELECT PatientID,DateOfBirth,DateDiagnosedHIVPositive,DateConfirmedHIVPositive,DateReadyStartART,Sex,BiometricsEnrollmentDate FROM tblPatients")

            for row in patients.fetchall():
                vals = {
                    'ctc_id': row.PatientID,
                    'dob': row.DateOfBirth,
                    'date_diagnosed_hiv': row.DateDiagnosedHIVPositive,
                    'date_confirmed_hiv_positive': row.DateConfirmedHIVPositive,
                    'date_started_art': row.DateReadyStartART,
                    'sex': row.Sex,
                    'biometric_date': row.BiometricsEnrollmentDate,
                    'reporting_id': self.reporting_id.id
                }
                client = self.env['dms.client'].search([('ctc_id', '=', row.PatientID)])
                if client:
                    pass
                else:
                    self.env['dms.client'].create(vals)
                    self.env.cr.commit()
            infants.execute("SELECT ExposedInfantID,MotherPatientID,Sex,DateOfBirth FROM tblExposedInfants")
            appointments.execute("SELECT * FROM tblAppointments where PatientID in " + str(self.get_clhiv()) + "")
            statuses.execute("SELECT * FROM tblStatus where PatientID in " + str(self.get_clhiv()) + "")
            tests.execute(
                "SELECT PatientID,TestTypeID,TestDate,ResultNumeric,ResultDate,ResultNotes,ResultReturnDate,DateInitiatedEAC,DateHVLTestAfterEAC,ResultsStatusID,DateCompletedEAC,RefVisitDate,OutcomeUpdatedThroughIntegration,IsTransferIn,TransferInType,TransferInRecGUID,PartialUpdateThroughIntegration FROM tblTests where PatientID in " + str(
                    self.get_clhiv()) + "")
            visits.execute(
                "SELECT PatientID,VisitDate,Weight,NowPregnant,TBScreeningID,TBRXIPTID,ARVStatusCode,ARVReasonCode,ARVCode,NutritionalStatusID,NutritionalSupplementID,Complications,RelevantCoMedication,TheHeight,WHOStage,FunctionalStatusCode,ARVAdherenceCode,EligibilityReasonCode,NumDaysDispensed,VisitTypeCode,LocationFacilityCode,HepatitisScreening,AntiTBStartDate,NoDaysIPTDrugsDispensed,ClientCategory,RefillVisitType,TBScreeningIDSameDayScreening,NowBreastfeeding,TBRXIPTIDStatusDate,EACStatusCode,EACStageID,CancerScreeningID,HepatitisCScreening,TBRXID,TBRXIDStatusDate,FPMethodOtherSpecify,CrAgTestResult,BPDiastolic,BPSystolic,CSFCrAgTestResult,GeneralVisitSubTypeId,KPCategoryCode,NoDaysTBDrugsDispensed,TotalRequiredDosageNumberOfDaysTB,PMTCTStatusCode,PMTCTStatusDate,CaCXManagementProcedureId,CaCXManagementProcedureStatusDate,ADRReported,TBPreventiveTreatmentPeriodId,TBCurativeTreatmentPeriodId,CaCXScreeningDate FROM tblVisits where PatientID in " + str(
                    self.get_clhiv()) + "")
            facility.execute(
                "SELECT HFRCode,HFRRegionCode,HFRDistrictCode,HFRFacilityCode,HFRHealthCentreCode,DBVersion FROM tblConfig")

            for infant in infants.fetchall():
                vals1 = {
                    'hei_id': infant.ExposedInfantID,
                    'mother_id': infant.MotherPatientID,
                    'dob': infant.DateOfBirth,
                    'sex': infant.Sex,
                    'reporting_id': self.reporting_id.id
                    }
                hei = self.env['dms.hei'].search([('hei_id', '=', infant.ExposedInfantID)])
                if hei:
                    pass
                else:
                    self.env['dms.hei'].create(vals1)
                    self.env.cr.commit()
            for fct in facility.fetchall():
                valsfaclity = {
                    'HFRCode': fct.HFRCode,
                    'DBVersion': fct.DBVersion,
                    'HFRRegionCode': fct.HFRRegionCode,
                    'HFRDistrictCode': fct.HFRDistrictCode,
                    'HFRHealthCentreCode': fct.HFRHealthCentreCode,
                    'reporting_id': self.reporting_id.id
                }
                hei = self.env['dms.client.facility'].search([('HFRCode', '=', fct.HFRCode)])
                if hei:
                    pass
                else:
                    self.env['dms.client.facility'].create(valsfaclity)
                    self.env.cr.commit()

            for appointment in appointments.fetchall():
                vals2 = {
                    'patient_id': appointment.PatientID,
                    'date_of_appointment': appointment.DateOfAppointment,
                    'date_appointment_given': appointment.DateAppointmentGiven,
                    'cancelled': appointment.Cancelled,
                    'notes': appointment.Notes,
                    'reporting_id': self.reporting_id.id
                }
                patient_appointment = self.env['dms.client.appointment'].search([('patient_id', '=', appointment.PatientID), ('date_of_appointment', '=', appointment.DateOfAppointment), ('date_appointment_given', '=', appointment.DateAppointmentGiven)])
                if patient_appointment:
                    pass
                else:
                    self.env['dms.client.appointment'].create(vals2)
                    self.env.cr.commit()

            for status in statuses.fetchall():
                vals_status = {
                    'patient_id': status.PatientID,
                    'status_date': status.StatusDate,
                    'status': status.Status,
                    'reporting_id': self.reporting_id.id

                }
                patient_status = self.env['dms.client.status'].search([('patient_id', '=', status.PatientID), ('status_date', '=', status.StatusDate), ('status', '=', status.Status)])
                if patient_status:
                    pass
                else:
                    self.env['dms.client.status'].create(vals_status)
                    self.env.cr.commit()

            for visit in visits.fetchall():
                vals_visits = {
                    'PatientID': visit.PatientID,
                    'VisitDate': visit.VisitDate,
                    'Weight': visit.Weight,
                    'NowPregnant': visit.NowPregnant,
                    'TBScreeningID': visit.TBScreeningID,
                    'TBRXIPTID': visit.TBRXIPTID,
                    'ARVStatusCode': visit.ARVStatusCode,
                    'ARVReasonCode': visit.ARVReasonCode,
                    'ARVCode': visit.ARVCode,
                    'NutritionalStatusID': visit.NutritionalStatusID,
                    'NutritionalSupplementID': visit.NutritionalSupplementID,
                    'Complications': visit.Complications,
                    'RelevantCoMedication': visit.RelevantCoMedication,
                    'TheHeight': visit.TheHeight,
                    'WHOStage': visit.WHOStage,
                    'FunctionalStatusCode': visit.FunctionalStatusCode,
                    'ARVAdherenceCode': visit.ARVAdherenceCode,
                    'EligibilityReasonCode': visit.EligibilityReasonCode,
                    'NumDaysDispensed': visit.NumDaysDispensed,
                    'VisitTypeCode': visit.VisitTypeCode,
                    'LocationFacilityCode': visit.LocationFacilityCode,
                    'HepatitisScreening': visit.HepatitisScreening,
                    'AntiTBStartDate': visit.AntiTBStartDate,
                    'NoDaysIPTDrugsDispensed': visit.NoDaysIPTDrugsDispensed,
                    'ClientCategory': visit.ClientCategory,
                    'RefillVisitType': visit.RefillVisitType,
                    'TBScreeningIDSameDayScreening': visit.TBScreeningIDSameDayScreening,
                    'NowBreastfeeding': visit.NowBreastfeeding,
                    'TBRXIPTIDStatusDate': visit.TBRXIPTIDStatusDate,
                    'EACStatusCode': visit.EACStatusCode,
                    'EACStageID': visit.EACStageID,
                    'CancerScreeningID': visit.CancerScreeningID,
                    'HepatitisCScreening': visit.HepatitisCScreening,
                    'TBRXID': visit.TBRXID,
                    'TBRXIDStatusDate': visit.TBRXIDStatusDate,
                    'FPMethodOtherSpecify': visit.FPMethodOtherSpecify,
                    'CrAgTestResult': visit.CrAgTestResult,
                    'BPDiastolic': visit.BPDiastolic,
                    'BPSystolic': visit.BPSystolic,
                    'CSFCrAgTestResult': visit.CSFCrAgTestResult,
                    'GeneralVisitSubTypeId': visit.GeneralVisitSubTypeId,
                    'KPCategoryCode': visit.KPCategoryCode,
                    'NoDaysTBDrugsDispensed': visit.NoDaysTBDrugsDispensed,
                    'TotalRequiredDosageNumberOfDaysTB': visit.TotalRequiredDosageNumberOfDaysTB,
                    'PMTCTStatusCode': visit.PMTCTStatusCode,
                    'PMTCTStatusDate': visit.PMTCTStatusDate,
                    'CaCXManagementProcedureId': visit.CaCXManagementProcedureId,
                    'CaCXManagementProcedureStatusDate': visit.CaCXManagementProcedureStatusDate,
                    'ADRReported': visit.ADRReported,
                    'TBPreventiveTreatmentPeriodId': visit.TBPreventiveTreatmentPeriodId,
                    'TBCurativeTreatmentPeriodId': visit.TBCurativeTreatmentPeriodId,
                    'CaCXScreeningDate': visit.CaCXScreeningDate,
                    'reporting_id': self.reporting_id.id
                }
                patient_visit = self.env['dms.client.visit'].search(
                    [('PatientID', '=', visit.PatientID), ('VisitDate', '=', visit.VisitDate)])
                if patient_visit:
                    pass
                else:
                    self.env['dms.client.visit'].create(vals_visits)
                    self.env.cr.commit()

            for test in tests.fetchall():
                vals_tests = {
                    'PatientID': test.PatientID,
                    'TestTypeID': test.TestTypeID,
                    'TestDate': test.TestDate,
                    'ResultNumeric': test.ResultNumeric,
                    'ResultDate': test.ResultDate,
                    'ResultNotes': test.ResultNotes,
                    'ResultReturnDate': test.ResultReturnDate,
                    'DateInitiatedEAC': test.DateInitiatedEAC,
                    'DateHVLTestAfterEAC': test.DateHVLTestAfterEAC,
                    'ResultsStatusID': test.ResultsStatusID,
                    'DateCompletedEAC': test.DateCompletedEAC,
                    'RefVisitDate': test.RefVisitDate,
                    'OutcomeUpdatedThroughIntegration': test.OutcomeUpdatedThroughIntegration,
                    'IsTransferIn': test.IsTransferIn,
                    'TransferInType': test.TransferInType,
                    'TransferInRecGUID': test.TransferInRecGUID,
                    'PartialUpdateThroughIntegration': test.PartialUpdateThroughIntegration,
                    'reporting_id': self.reporting_id.id
                }
                patient_test = self.env['dms.client.test'].search(
                    [('PatientID', '=', test.PatientID), ('TestDate', '=', test.TestDate),('TestTypeID', '=', test.TestTypeID)])
                if patient_test:
                    pass
                else:
                    self.env['dms.client.test'].create(vals_tests)
                    self.env.cr.commit()
        except pyodbc.Error as ex:
            sqlstate = ex.args[0]
            print(f"Error connecting to database: {sqlstate}")
            exit()

    def get_clhiv(self):
        clhivs = self.env['dms.client'].search([('ctc_id', '!=', '')])
        ctc_ids = []
        for clhiv in clhivs:
            ctc_ids.append(clhiv.ctc_id)
        return tuple(ctc_ids)






