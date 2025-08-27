from odoo import fields, models, api, _
import tempfile
import binascii
import xlrd
from odoo.exceptions import UserError
from datetime import date, datetime, timedelta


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
        pending = self.env['dms.file.upload'].search([('status', '=', 'pending'), ('file_type', '=', 'txcurr')])
        for pg in pending:
            try:
                fp = tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx")
                fp.write(binascii.a2b_base64(pg.attachment))
                fp.seek(0)
                fp.close()
            except:
                raise UserError("Invalid File")
            workbook = xlrd.open_workbook(fp.name, on_demand=True)
            sheet = workbook.sheet_by_index(0)

            if sheet.ncols == 0:
                return

            first_row = []
            for col in range(sheet.ncols):
                first_row.append(sheet.cell_value(0, col))

            import_profile_lines = []
            for row in range(1, sheet.nrows):
                line = {}
                for col in range(sheet.ncols):
                    line[first_row[col]] = sheet.cell_value(row, col)
                import_profile_lines.append(line)
            client_lines = []
            txcurr_lines = []
            for profile in import_profile_lines:
                if profile.get('Date of Birth (Day-Month-Year)'):
                    excel_date = int(profile.get('Date of Birth (Day-Month-Year)'))
                    dob = datetime.fromordinal(datetime(1900, 1, 1).toordinal() + excel_date - 2)
                else:
                    dob = None

                if profile.get('Date First Positive HIV Test (Day-Month-Year)'):
                    diagnos_date = int(profile.get('Date First Positive HIV Test (Day-Month-Year)'))
                    diagnos_date = datetime.fromordinal(datetime(1900, 1, 1).toordinal() + diagnos_date - 2)
                else:
                    diagnos_date = None

                if profile.get('Date Confirmed HIV Positive (Day-Month-Year)'):
                    confirmed_date = int(profile.get('Date Confirmed HIV Positive (Day-Month-Year)'))
                    confirmed_date = datetime.fromordinal(datetime(1900, 1, 1).toordinal() + confirmed_date - 2)
                else:
                    confirmed_date = None

                if profile.get('First time on ARVs (Day-Month-Year)'):
                    start_art_date = int(profile.get('First time on ARVs (Day-Month-Year)'))
                    start_art_date = datetime.fromordinal(datetime(1900, 1, 1).toordinal() + start_art_date - 2)
                else:
                    start_art_date = None

                if profile.get('BiometricsEnrollmentDate'):
                    biometric_date = int(profile.get('BiometricsEnrollmentDate'))
                    biometric_date = datetime.fromordinal(datetime(1900, 1, 1).toordinal() + biometric_date - 2)
                else:
                    biometric_date = None
                if profile.get('Last Visit date (Day-Month-Year)'):
                    lastvisitdate = int(profile.get('Last Visit date (Day-Month-Year)'))
                    lastvisitdate = datetime.fromordinal(datetime(1900, 1, 1).toordinal() + lastvisitdate - 2)
                else:
                    lastvisitdate = None

                if profile.get('Next Appointment (Day-Month-Year)'):
                    nextappdate = int(profile.get('Next Appointment (Day-Month-Year)'))
                    nextappdate = datetime.fromordinal(datetime(1900, 1, 1).toordinal() + nextappdate - 2)
                else:
                    nextappdate = None
                if profile.get('Most Recent HVL Test Date (Day-Month-Year)'):
                    latest_hvl_test_date = int(profile.get('Most Recent HVL Test Date (Day-Month-Year)'))
                    latest_hvl_test_date = datetime.fromordinal(datetime(1900, 1, 1).toordinal() + latest_hvl_test_date - 2)
                else:
                    latest_hvl_test_date = None
                if profile.get('Most Recent HVL Results Date (Day-Month-Year)'):
                    latest_hvl_test_results_date = int(profile.get('Most Recent HVL Results Date (Day-Month-Year)'))
                    latest_hvl_test_results_date = datetime.fromordinal(
                        datetime(1900, 1, 1).toordinal() + latest_hvl_test_results_date - 2)
                else:
                    latest_hvl_test_results_date = None
                if profile.get('VerificationStatusDate'):
                    verification_status_date = int(profile.get('VerificationStatusDate'))
                    verification_status_date = datetime.fromordinal(
                        datetime(1900, 1, 1).toordinal() + verification_status_date - 2)
                else:
                    verification_status_date = None

                client_lines.append({
                    'ctc_id': profile.get('CTC ID'),
                    'dob': dob,
                    'date_diagnosed_hiv': diagnos_date,
                    'date_confirmed_hiv_positive': confirmed_date,
                    'date_started_art': start_art_date,
                    'sex': profile.get('Sex'),
                    'biometric_date': biometric_date,
                    'txcurr_id': pg.id

                })
                txcurr_lines.append({
                    'ctc_id': profile.get('CTC ID'),
                    'dob': dob,
                    'date_diagnosed_hiv': diagnos_date,
                    'date_confirmed_hiv_positive': confirmed_date,
                    'date_started_art': start_art_date,
                    'sex': profile.get('Sex'),
                    'hfr_code': profile.get('HFR code'),
                    'facility_name': profile.get('Facility Name'),
                    'region': profile.get('Region'),
                    'council': profile.get('Council'),
                    'biometric_enrollment_date':biometric_date,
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
                    'financial_year': pg.financial_year,
                    'financial_year_quoter': pg.financial_year_quarter,
                    'reporting_month': pg.reporting_month,
                    'verification_status_date': verification_status_date,
                    'report_id': pg.id
                })
            #print(client_lines)
            for client_line in client_lines:
                # print(client_line["ctc_id"])
                client = self.env['dms.client'].search([('ctc_id', '=', client_line["ctc_id"])])
                if client:
                    pass
                else:
                    self.env['dms.client'].create(client_line)
                    self.env.cr.commit()

            for txcurr_line in txcurr_lines:
                # print(client_line["ctc_id"])
                txcurr = self.env['dms.txcurr'].search(
                    [('ctc_id', '=', txcurr_line["ctc_id"]), ('last_visit_date', '=', txcurr_line["last_visit_date"]),
                     ('financial_year', '=', txcurr_line["financial_year"]),
                     ('financial_year_quoter', '=', txcurr_line["financial_year_quoter"])])
                if txcurr:
                    pass
                else:
                    self.env['dms.txcurr'].create(txcurr_line)
                    self.env.cr.commit()

        self.sudo().write({'status': 'completed'})

    def read_hei_list(self):
        pending = self.env['dms.file.upload'].search([('status', '=', 'pending'), ('file_type', '=', 'hei')])
        for pg in pending:
            try:
                fp = tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx")
                fp.write(binascii.a2b_base64(pg.attachment))
                fp.seek(0)
                fp.close()
            except:
                raise UserError("Invalid File")
            workbook = xlrd.open_workbook(fp.name, on_demand=True)
            sheet = workbook.sheet_by_index(0)

            if sheet.ncols == 0:
                return

            first_row = []
            for col in range(sheet.ncols):
                first_row.append(sheet.cell_value(0, col))

            import_profile_lines = []
            for row in range(1, sheet.nrows):
                line = {}
                for col in range(sheet.ncols):
                    line[first_row[col]] = sheet.cell_value(row, col)
                import_profile_lines.append(line)
            hei_lines = []
            hei_list_lines = []
            for profile in import_profile_lines:
                if profile.get('Date of Birth (Day-Month-Year)'):
                    excel_date = int(profile.get('Date of Birth (Day-Month-Year)'))
                    dob = datetime.fromordinal(datetime(1900, 1, 1).toordinal() + excel_date - 2)
                else:
                    dob = None

                if profile.get('InfantStatusDate'):
                    infant_status_date = int(profile.get('InfantStatusDate'))
                    infant_status_date = datetime.fromordinal(datetime(1900, 1, 1).toordinal() + infant_status_date - 2)
                else:
                    infant_status_date = None

                if profile.get('DateResultsGiven'):
                    date_results_given = int(profile.get('DateResultsGiven'))
                    date_results_given = datetime.fromordinal(datetime(1900, 1, 1).toordinal() + date_results_given - 2)
                else:
                    date_results_given = None

                if profile.get('First DBS Test Date'):
                    first_dbs_test_date = int(profile.get('First DBS Test Date'))
                    first_dbs_test_date = datetime.fromordinal(datetime(1900, 1, 1).toordinal() + first_dbs_test_date - 2)
                else:
                    first_dbs_test_date = None

                if profile.get('Last status date'):
                    last_status_date = int(profile.get('Last status date'))
                    last_status_date = datetime.fromordinal(datetime(1900, 1, 1).toordinal() + last_status_date - 2)
                else:
                    last_status_date = None
                if profile.get('Last Visit date'):
                    last_visit_date = int(profile.get('Last Visit date'))
                    last_visit_date = datetime.fromordinal(datetime(1900, 1, 1).toordinal() + last_visit_date - 2)
                else:
                    last_visit_date = None

                hei_lines.append({
                    'hei_id': profile.get('HEI ID'),
                    'mother_id': profile.get('MotherPatientID'),
                    'dob': dob,
                    'sex': profile.get('Sex'),
                    'first_dbs_test_date': first_dbs_test_date,
                    'test_result_id': profile.get('TestResultID'),
                    'facility_name': profile.get('Facility Name'),
                    'hfr_code': profile.get('HFR code')
                })
                hei_list_lines.append({
                    'hei_id': profile.get('HEI ID'),
                    'mother_id': profile.get('MotherPatientID'),
                    'dob': dob,
                    'sex': profile.get('Sex'),
                    'first_dbs_test_date': first_dbs_test_date,
                    'test_result_id': profile.get('TestResultID'),
                    'facility_name': profile.get('Facility Name'),
                    'hfr_code': profile.get('HFR code'),
                    'region': profile.get('Region'),
                    'council': profile.get('Council'),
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
                    'report_id': pg.id,
                    'financial_year': pg.financial_year,
                    'financial_year_quarter': pg.financial_year_quarter
                })
                # print(client_lines)
                for hei_line in hei_lines:
                    # print(client_line["ctc_id"])
                    hei = self.env['dms.hei'].search([('hei_id', '=', hei_line["hei_id"])])
                    if hei:
                        pass
                    else:
                        self.env['dms.hei'].create(hei_line)
                        self.env.cr.commit()

                for hei_list_line in hei_list_lines:
                    # print(client_line["ctc_id"])
                    heilist = self.env['dms.hei.list'].search([('hei_id', '=', hei_list_line["hei_id"]), ('last_visit_date', '=', hei_list_line["last_visit_date"]),
                                                            ('financial_year', '=', hei_list_line["financial_year"]), ('financial_year_quarter', '=', hei_list_line["financial_year_quarter"])])
                    if heilist:
                        pass
                    else:
                        self.env['dms.hei.list'].create(hei_list_line)
                        self.env.cr.commit()

            self.sudo().write({'status': 'completed'})