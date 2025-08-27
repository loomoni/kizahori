import datetime

from odoo import fields, models
from odoo.exceptions import UserError
from datetime import datetime


import xlrd
import tempfile
import binascii


class ImportTXCurrWiz(models.TransientModel):
    _name = 'import.txcurr.monthly.wiz'

    import_file = fields.Binary('Upload File')
    filename = fields.Char('Filename')

    txcurr_id = fields.Many2one('dms.txcurr', 'Uploading TXCURR monthly')
    attachment_id = fields.Many2one(
        'ir.attachment', string="Data",
        help="Used to access datas without search function")

    def import_data(self):
        try:
            fp = tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx")
            fp.write(binascii.a2b_base64(self.import_file))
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
        for profile in import_profile_lines:
           # print(profile.get('Date of Birth (Day-Month-Year)'))
            if profile.get('Date First Positive HIV Test (Day-Month-Year)'):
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

            client_lines.append({
                'ctc_id': profile.get('CTC ID'),
                'dob': dob,
                'date_diagnosed_hiv': diagnos_date,
                'date_confirmed_hiv_positive':confirmed_date,
                'date_started_art': start_art_date,
                'sex': profile.get('Sex'),
                'biometric_date': biometric_date,
                'txcurr_id': self.txcurr_id.id

            })
            #print(client_lines)
            for client_line in client_lines:
                print(client_line["ctc_id"])
                client = self.env['dms.client'].search([('ctc_id', '=', client_line["ctc_id"])])
                if client:
                    pass
                else:
                    self.env['dms.client'].create(client_line)
                    self.env.cr.commit()







