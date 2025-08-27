from odoo import fields, models, api, _
from odoo.exceptions import ValidationError
import requests
import json


class Client(models.Model):
    '''Defining a client model.'''

    _name = 'dms.client'
    _description = 'Client'

    ctc_id = fields.Char(string='CTC ID', required=True)
    dob = fields.Date(string='Date of birth')
    date_diagnosed_hiv = fields.Date(string='Date first tested positive')
    date_confirmed_hiv_positive = fields.Date(string='Date confirmed HIV positive')
    date_started_art = fields.Date(string='Date Started ART')
    sex = fields.Char(string='Sex')
    linked = fields.Boolean(string='Linked',default=False)
    linked_date = fields.Date(string='Linked Date')
    beneficiary_id = fields.Char(string='Beneficiary ID')
    facility_name = fields.Char(string='Facility')
    hfr_code = fields.Char(string='HFR CODE')
    region_id = fields.Many2one('bems.region', 'Region')
    council_id = fields.Many2one('bems.council', 'Council')
    biometric_date = fields.Date(string='Biometric enrollment date')
    reporting_id = fields.Integer('Uploading Access DB')
    txcurr_id = fields.Many2one('dms.txcurr.upload', 'TXCURR')

    _sql_constraints = [
        ('uniq_name', 'unique(ctc_id)', "CTC ID already mapped"),
    ]


class HEI(models.Model):
    '''Defining a HEI model.'''

    _name = 'dms.hei'
    _description = 'HEI'

    hei_id = fields.Char(string='HEI ID', required=True)
    mother_id = fields.Char(string='Mother CTC ID', required=True)
    dob = fields.Date(string='Date of birth',required=True)
    # sex = fields.Char(string='Sex')
    sex = fields.Selection([('Male', 'Male'), ('Female', 'Female')], string='Sex')
    linked = fields.Boolean(string='Linked',default=False)
    linked_date = fields.Date(string='Linked Date')
    beneficiary_id = fields.Char(string='Beneficiary ID')
    fo_date = fields.Date(string='FO Date')
    fo_code = fields.Char(string='FO CODE')
    first_dbs_test_date = fields.Date(string='First DBS Test Date')
    test_result_id = fields.Char(string='Test Results ID')
    facility_name = fields.Char(string='Facility')
    hfr_code = fields.Char(string='HFR CODE')
    region_id = fields.Many2one('bems.region', 'Region')
    council_id = fields.Many2one('bems.council', 'Council')
    reporting_id = fields.Many2one('dms.access.db', 'Uploading Access DB')

    _sql_constraints = [
        ('uniq_name', 'unique(hei_id)', "HEI ID already mapped"),
    ]


class ClientAppointment(models.Model):
    '''Defining a Client Appointment model.'''

    _name = 'dms.client.appointment'
    _description = 'Appointments'

    patient_id = fields.Char(string='Patient ID', required=True)
    date_of_appointment = fields.Date(string='Appointment Date', required=True)
    date_appointment_given = fields.Date(string='Date appointment given',required=True)
    cancelled = fields.Char(string='Cancelled',required=True)
    notes = fields.Char(string='Notes')
    reporting_id = fields.Many2one('dms.access.db', 'Uploading Access DB')


class ClientStatus(models.Model):
    '''Defining a Client Statuses model.'''

    _name = 'dms.client.status'
    _description = 'Statuses'

    patient_id = fields.Char(string='Patient ID', required=True)
    status_date = fields.Date(string='Date', required=True)
    status = fields.Char(string='Status')
    reporting_id = fields.Many2one('dms.access.db', 'Uploading Access DB')


class ClientVisits(models.Model):
    '''Defining a Client Visits model.'''

    _name = 'dms.client.visit'
    _description = 'Visits'

    PatientID = fields.Char(string='Patient ID', required=True)
    VisitDate = fields.Date(string='Visit Date', required=True)
    Weight = fields.Char(string='Weight',)
    NowPregnant = fields.Char(string='NowPregnant')
    TBScreeningID = fields.Char(string='TBScreeningID')
    TBRXIPTID = fields.Char(string='TBRXIPTID')
    ARVStatusCode = fields.Char(string='ARVStatusCode')
    ARVReasonCode = fields.Char(string='ARVReasonCode')
    ARVCode = fields.Char(string='ARVCode')
    NutritionalStatusID = fields.Char(string='NutritionalStatusID')
    NutritionalSupplementID = fields.Char(string='NutritionalSupplementID')
    Complications = fields.Char(string='Complications')
    RelevantCoMedication = fields.Char(string='RelevantCoMedication')
    TheHeight = fields.Char(string='TheHeight')
    WHOStage = fields.Char(string='WHOStage')
    FunctionalStatusCode = fields.Char(string='FunctionalStatusCode')
    ARVAdherenceCode = fields.Char(string='ARVAdherenceCode')
    EligibilityReasonCode = fields.Char(string='EligibilityReasonCode')
    NumDaysDispensed = fields.Char(string='NumDaysDispensed')
    VisitTypeCode = fields.Char(string='VisitTypeCode')
    LocationFacilityCode = fields.Char(string='LocationFacilityCode')
    HepatitisScreening = fields.Char(string='HepatitisScreening')
    AntiTBStartDate = fields.Date(string='AntiTBStartDate')
    NoDaysIPTDrugsDispensed = fields.Char(string='NoDaysIPTDrugsDispensed')
    ClientCategory = fields.Char(string='ClientCategory')
    RefillVisitType = fields.Char(string='RefillVisitType')
    TBScreeningIDSameDayScreening = fields.Char(string='TBScreeningIDSameDayScreening')
    NowBreastfeeding = fields.Char(string='NowBreastfeeding')
    TBRXIPTIDStatusDate = fields.Date(string='TBRXIPTIDStatusDate')
    EACStatusCode = fields.Char(string='EACStatusCode')
    EACStageID = fields.Char(string='EACStageID')
    CancerScreeningID = fields.Char(string='CancerScreeningID')
    HepatitisCScreening = fields.Char(string='HepatitisCScreening')
    TBRXID = fields.Char(string='TBRXID')
    TBRXIDStatusDate = fields.Date(string='TBRXIDStatusDate')
    FPMethodOtherSpecify = fields.Char(string='FPMethodOtherSpecify')
    CrAgTestResult = fields.Char(string='CrAgTestResult')
    BPDiastolic = fields.Char(string='BPDiastolic')
    BPSystolic = fields.Char(string='BPSystolic')
    CSFCrAgTestResult = fields.Char(string='CSFCrAgTestResult')
    GeneralVisitSubTypeId = fields.Char(string='GeneralVisitSubTypeId')
    KPCategoryCode = fields.Char(string='KPCategoryCode')
    NoDaysTBDrugsDispensed = fields.Char(string='NoDaysTBDrugsDispensed')
    TotalRequiredDosageNumberOfDaysTB = fields.Char(string='TotalRequiredDosageNumberOfDaysTB')
    PMTCTStatusCode = fields.Char(string='PMTCTStatusCode')
    PMTCTStatusDate = fields.Date(string='PMTCTStatusDate')
    CaCXManagementProcedureId = fields.Char(string='CaCXManagementProcedureId')
    CaCXManagementProcedureStatusDate = fields.Date(string='CaCXManagementProcedureStatusDate')
    ADRReported = fields.Char(string='ADRReported')
    TBPreventiveTreatmentPeriodId = fields.Char(string='TBPreventiveTreatmentPeriodId')
    TBCurativeTreatmentPeriodId = fields.Char(string='TBCurativeTreatmentPeriodId')
    CaCXScreeningDate = fields.Date(string='CaCXScreeningDate')
    reporting_id = fields.Many2one('dms.access.db', 'Uploading Access DB')


class ClientTests(models.Model):
    '''Defining a Client Tests model.'''

    _name = 'dms.client.test'
    _description = 'Tests'

    PatientID = fields.Char(string='Patient ID', required=True)
    TestDate = fields.Date(string='Test Date', required=True)
    TestTypeID = fields.Char(string='TestTypeID')
    ResultNumeric = fields.Char(string='ResultNumeric')
    ResultDate = fields.Char(string='ResultDate')
    ResultNotes = fields.Char(string='ResultNotes')
    ResultReturnDate = fields.Char(string='ResultReturnDate')
    DateInitiatedEAC = fields.Char(string='DateInitiatedEAC')
    DateHVLTestAfterEAC = fields.Char(string='ResultsStatusID')
    ResultsStatusID = fields.Char(string='ResultsStatusID')
    DateCompletedEAC = fields.Char(string='DateCompletedEAC')
    RefVisitDate = fields.Date(string='RefVisitDate',)
    OutcomeUpdatedThroughIntegration = fields.Char(string='OutcomeUpdatedThroughIntegration')
    IsTransferIn = fields.Char(string='IsTransferIn')
    TransferInType = fields.Char(string='TransferInType')
    TransferInRecGUID = fields.Char(string='TransferInRecGUID')
    PartialUpdateThroughIntegration = fields.Char(string='PartialUpdateThroughIntegration')
    reporting_id = fields.Many2one('dms.access.db', 'Uploading Access DB')


class ClientFacility(models.Model):
    '''Defining a Client facilities model.'''

    _name = 'dms.client.facility'
    _description = 'Facilities'

    HFRCode = fields.Char(string="HFR CODE")
    DBVersion = fields.Char(string="DBVersion")
    HFRRegionCode = fields.Char(string="HFRRegionCode")
    HFRDistrictCode = fields.Char(string="HFRDistrictCode")
    HFRHealthCentreCode = fields.Char(string="HFRHealthCentreCode")
    reporting_id = fields.Many2one('dms.access.db', 'Uploading Access DB')

    _sql_constraints = [
        ('uniq_name', 'unique(HFRCode)', "HFRCode already exist"),
    ]





