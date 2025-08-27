from odoo import fields, models, api, _
import tempfile
import binascii
import xlrd
from odoo.exceptions import UserError
from datetime import date, datetime, timedelta
import pandas as pd
import numpy as np


class FileUpload(models.Model):
    '''Defining a File Upload model.'''

    _name = 'dms.file.upload'
    _description = 'File UPLOAD'

    name = fields.Char(string="name")
    date = fields.Date(string="Uploaded date")
    path = fields.Char("Path")
    attachment = fields.Binary(string='File', help="Document data")
    status = fields.Selection([
        ('pending', 'Pending'),
        ('completed', 'Completed'),


    ], string='Status', default='pending')
    partner_id = fields.Many2one('dms.partner', 'Implementing Partner')
    financial_year = fields.Char('Financial Year')
    financial_year_quarter = fields.Char('Financial Quarter')
    uploaded_txcurr_ids = fields.One2many('dms.txcurr', 'report_id', help="Related clients")
    reporting_month = fields.Selection([
        ('JAN', 'January'),
        ('FEB', 'February'),
        ('MAR', 'March'),
        ('APR', 'April'),
        ('MAY', 'May'),
        ('JUN', 'June'),
        ('JUL', 'July'),
        ('AUG', 'August'),
        ('SEP', 'September'),
        ('OCT', 'October'),
        ('NOV', 'November'),
        ('DEC', 'December')

    ], string='Reporting Month', index=True, copy=False, required=True)
    user_id = fields.Many2one(
        'res.users', string='Owner',
        default=lambda self: self.env.user,
        help="""Owner name, if the document belongs to a specific partner""")
    file_type = fields.Selection([
        ('txcurr', 'TXCURR'),
        ('rtt', 'RTT'),
        ('eac', 'EAC'),
        ('hei', 'HEI LIST')],
        string='File Type')
    content_url = fields.Char(
        string='Content Url', help="It store the URL for url type documents")

    def action_upload_document(self):
        """Function it works while uploading a file, and it adds some basic
        information about the file"""
        # important to maintain extension and name as different
        attachment_id = self.env['ir.attachment'].sudo().create({
            'name': self.name,
            'db_datas': self.attachment,
            'res_model': 'dms.file.upload',
            'res_id': self.id,
            'public': True,
        })
        self.sudo().write({
            'name': self.name,
            'date': fields.Date.today(),
            'user_id': self.env.uid,
            'financial_year': self.env['dms.financial.year'].get_current(),
            'financial_year_quarter': self.env['financial.year.quoter'].get_current(),
            'content_url':
                f"/web/content/{attachment_id.id}/{self.name}",
        })

    def read_excel_file(self):
        #self.ensure_one()

        try:
            # Decode file
            import io
            import base64

            pending = self.env['dms.file.upload'].search([('status', '=', 'pending'), ('file_type', '=', 'txcurr')])
            for pend in pending:
                data = base64.b64decode(pend.attachment)
                df = pd.read_excel(io.BytesIO(data), engine='openpyxl')
                df = df.replace({np.nan: None})

                # Process in chunks to handle large files
                chunk_size = 10000
                total_rows = len(df)
                processed = 0

                for start in range(0, total_rows, chunk_size):
                    chunk = df.iloc[start:start + chunk_size]
                    self._process_chunk(chunk, pend)
                    processed += len(chunk)

                    # Optional: log progress
                    self.env.cr.commit()  # Commit each chunk to avoid rollback
                pend.sudo().write({'status': 'completed'})

        except Exception as e:
            raise UserError(_("Error processing file: %s") % str(e))

    def _process_chunk(self, chunk, pend):
        """
        Process each chunk of data.
        Example: Create records in a model.
        """
        txcurr = self.env['dms.txcurr']  # Replace with your model

        for _, profile in chunk.iterrows():
            if profile.get('Date of Birth (Day-Month-Year)'):
                dob = profile.get('Date of Birth (Day-Month-Year)')
            else:
                dob = None

            if profile.get('Date First Positive HIV Test (Day-Month-Year)'):
                diagnos_date = profile.get('Date First Positive HIV Test (Day-Month-Year)')
            else:
                diagnos_date = None

            if profile.get('Date Confirmed HIV Positive (Day-Month-Year)'):
                confirmed_date = profile.get('Date Confirmed HIV Positive (Day-Month-Year)')
            else:
                confirmed_date = None

            if profile.get('First time on ARVs (Day-Month-Year)'):
                start_art_date = profile.get('First time on ARVs (Day-Month-Year)')
            else:
                start_art_date = None

            if profile.get('BiometricsEnrollmentDate'):
                biometric_date = profile.get('BiometricsEnrollmentDate')
            else:
                biometric_date = None
            if profile.get('Last Visit date (Day-Month-Year)'):
                lastvisitdate = profile.get('Last Visit date (Day-Month-Year)')
            else:
                lastvisitdate = None

            if profile.get('Next Appointment (Day-Month-Year)'):
                nextappdate = profile.get('Next Appointment (Day-Month-Year)')
            else:
                nextappdate = None
            if profile.get('Most Recent HVL Test Date (Day-Month-Year)'):
                latest_hvl_test_date =profile.get('Most Recent HVL Test Date (Day-Month-Year)')
            else:
                latest_hvl_test_date = None
            if profile.get('Most Recent HVL Results Date (Day-Month-Year)'):
                latest_hvl_test_results_date = profile.get('Most Recent HVL Results Date (Day-Month-Year)')
            else:
                latest_hvl_test_results_date = None
            if profile.get('VerificationStatusDate'):
                verification_status_date = profile.get('VerificationStatusDate')
            else:
                verification_status_date = None

            client = self.env['dms.client'].search([('ctc_id', '=', profile.get('CTC ID'))])
            if client:
                pass
            else:
                client_lines = {
                    'ctc_id': profile.get('CTC ID'),
                    'dob': dob,
                    'date_diagnosed_hiv': diagnos_date,
                    'date_confirmed_hiv_positive': confirmed_date,
                    'date_started_art': start_art_date,
                    'sex': profile.get('Sex'),
                    'biometric_date': biometric_date,
                    'txcurr_id': pend.id
                }
                if profile.get('CTC ID') and dob and profile.get('Sex'):
                    self.env['dms.client'].create(client_lines)

            txcurr_exist = self.env['dms.txcurr'].search(
                [('ctc_id', '=', profile.get('CTC ID')), ('last_visit_date', '=', lastvisitdate),
                 ('financial_year', '=', pend.financial_year),
                 ('financial_year_quoter', '=', pend.financial_year_quarter)])
            if txcurr_exist:
                pass
            else:
                exist_profile = self.env['beneficiary.profile'].search([('ctc_id', '=', profile.get('CTC ID')),('bid', '!=', '')])
                if exist_profile:
                    exist = True
                else:
                    exist = False
                vals = {
                    'ctc_id': profile.get('CTC ID'),
                    'dob': dob,
                    'date_diagnosed_hiv': diagnos_date,
                    'date_confirmed_hiv_positive': confirmed_date,
                    'date_started_art': start_art_date,
                    'sex': profile.get('Sex'),
                    'hfr_code': profile.get('HFR code'),
                    'facility_name': profile.get('Facility Name'),
                    'region': profile.get('Region'),
                    'region_id': profile.get('region_id'),
                    'council': profile.get('Council'),
                    'council_id': profile.get('council_id'),
                    'biometric_enrollment_date': biometric_date,
                    'today_age': profile.get('Age  of Today'),
                    'weight': profile.get('Weight'),
                    'height': profile.get('Height'),
                    'last_visit_date': lastvisitdate,
                    'next_appointment_date': nextappdate,
                    'three_mmd_eligible': profile.get('3 MMD ELIGIBLE (Yes/NO)'),
                    'six_mmd_eligible': profile.get('6 MMD ELIGIBLE (Yes/NO)'),
                    'number_of_days_on_art': profile.get('Number Days Dispensed ART Drugs'),
                    'arv_adherence_status': profile.get('ARV Adherence Status (G or P) (code 11)'),
                    'arv_code': profile.get('ARV Code (code 10)'),
                    'client_category_on_art': profile.get('Client Category on ART (code 17)'),
                    'art_status': profile.get('ART Status'),
                    'latest_hvl_test_date': latest_hvl_test_date,
                    'latest_hvl_results_date': latest_hvl_test_results_date,
                    'latest_hvl_results': profile.get('Most Recent HVL Results'),
                    'follow_up_status': profile.get('Follow up Status (code 16)'),
                    'is_pregnant': profile.get('Pregnant (yes or no)'),
                    'is_breastfeeding': profile.get('BreastFeeding (yes or no)'),
                    'tb_screening_status': profile.get('TB Screening Status'),
                    'tb_status': profile.get('TPT Status (code 18)'),
                    'verification_status': profile.get('VerificationStatus'),
                    'financial_year': pend.financial_year,
                    'financial_year_quoter': pend.financial_year_quarter,
                    'reporting_month': pend.reporting_month,
                    'verification_status_date': verification_status_date,
                    'report_id': pend.id,
                    'is_enrolled': exist
                }
                txcurr.create(vals)

    def read_hei_list(self):
        # self.ensure_one()

        try:
            # Decode file
            import io
            import base64

            pending = self.env['dms.file.upload'].search([('status', '=', 'pending'), ('file_type', '=', 'hei')])
            for pend in pending:
                data = base64.b64decode(pend.attachment)
                df = pd.read_excel(io.BytesIO(data), engine='openpyxl')
                df = df.replace({np.nan: None})

                # Process in chunks to handle large files
                chunk_size = 10000
                total_rows = len(df)
                processed = 0

                for start in range(0, total_rows, chunk_size):
                    chunk = df.iloc[start:start + chunk_size]
                    self._process_hei_chunk(chunk, pend)
                    processed += len(chunk)

                    # Optional: log progress
                    self.env.cr.commit()  # Commit each chunk to avoid rollback
                pend.sudo().write({'status': 'completed'})

        except Exception as e:
            raise UserError(_("Error processing file: %s") % str(e))

    def _process_hei_chunk(self, chunk, pend):
        """
        Process each chunk of data.
        Example: Create records in a model.
        """
        hei_list = self.env['dms.hei.list']  # Replace with your model

        for _, profile in chunk.iterrows():
            if profile.get('Date of Birth (Day-Month-Year)'):
                dob = profile.get('Date of Birth (Day-Month-Year)')
            else:
                dob = None

            if profile.get('InfantStatusDate'):
                infant_status_date = profile.get('InfantStatusDate')
            else:
                infant_status_date = None

            if profile.get('DateResultsGiven'):
                date_results_given = profile.get('DateResultsGiven')
            else:
                date_results_given = None

            if profile.get('First DBS Test Date'):
                first_dbs_test_date = profile.get('First DBS Test Date')
            else:
                first_dbs_test_date = None

            if profile.get('Last status date'):
                last_status_date = profile.get('Last status date')
            else:
                last_status_date = None
            if profile.get('Last Visit date'):
                last_visit_date = profile.get('Last Visit date')
            else:
                last_visit_date = None

            hei = self.env['dms.hei'].search([('hei_id', '=', profile.get('HEI ID'))])
            if hei:
                pass
            else:
                hei_lines = {
                    'hei_id': profile.get('HEI ID'),
                    'mother_id': profile.get('MotherPatientID'),
                    'dob': dob,
                    'sex': profile.get('Sex'),
                    'first_dbs_test_date': first_dbs_test_date,
                    'test_result_id': profile.get('TestResultID'),
                    'facility_name': profile.get('Facility Name'),
                    'hfr_code': profile.get('HFR code')
                }
                if profile.get('HEI ID') and profile.get('MotherPatientID') and dob and profile.get('Sex'):
                    self.env['dms.hei'].create(hei_lines)

            heilist = self.env['dms.hei.list'].search(
                [('hei_id', '=', profile.get('HEI ID')), ('last_visit_date', '=', last_visit_date),
                 ('financial_year', '=', pend.financial_year),
                 ('financial_year_quarter', '=', pend.financial_year_quarter)])
            if heilist:
                pass
            else:
                exist_profile = self.env['beneficiary.profile'].search(
                    [('hei_id', '=', profile.get('HEI ID')), ('bid', '!=', '')])
                if exist_profile:
                    exist = True
                else:
                    exist = False
                vals = {
                    'hei_id': profile.get('HEI ID'),
                    'mother_id': profile.get('MotherPatientID'),
                    'dob': dob,
                    'sex': profile.get('Sex'),
                    'first_dbs_test_date': first_dbs_test_date,
                    'test_result_id': profile.get('TestResultID'),
                    'facility_name': profile.get('Facility Name'),
                    'hfr_code': profile.get('HFR code'),
                    'region': profile.get('Region'),
                    'region_id': profile.get('region_id'),
                    'council': profile.get('Council'),
                    'council_id': profile.get('council_id'),
                    'age': profile.get('Age'),
                    'weight': profile.get('Weight'),
                    'last_visit_date': last_visit_date,
                    'infantStatusDate': infant_status_date,
                    'infantStatusCode': profile.get('InfantStatusCode'),
                    'testingAgeCategory': profile.get('TestingAgeCategory'),
                    'HIVTestTypeID': profile.get('HIVTestTypeID'),
                    'follow_up_status': profile.get('Follow up Status'),
                    'PMTCT_FO_Code': profile.get('PMTCT_FO_Code'),
                    'last_test_type': profile.get('Last test type'),
                    'last_test_results': profile.get('Last test results'),
                    'last_fo_status': profile.get('Last FO status'),
                    'dbs_not_collected': profile.get('DBS Not Collected'),
                    'dateResultsGiven': date_results_given,
                    'last_status_date': last_status_date,
                    'report_id': pend.id,
                    'reporting_month': pend.reporting_month,
                    'financial_year': pend.financial_year,
                    'financial_year_quarter': pend.financial_year_quarter,
                    'is_enrolled': exist
                }
                hei_list.create(vals)


