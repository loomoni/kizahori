from odoo import models, fields, api, _
from odoo.exceptions import UserError
import pandas as pd


class ExcelImportWizard(models.TransientModel):
    _name = 'excel.import.wizard'
    _description = 'Excel Import Wizard'

    excel_file = fields.Binary(string="Excel File", required=True)
    file_name = fields.Char(string="File Name")

    def action_import(self):
        self.ensure_one()

        try:
            # Decode file
            import io
            import base64

            data = base64.b64decode(self.excel_file)
            df = pd.read_excel(io.BytesIO(data), engine='openpyxl')

            # Process in chunks to handle large files
            chunk_size = 1000
            total_rows = len(df)
            processed = 0

            for start in range(0, total_rows, chunk_size):
                chunk = df.iloc[start:start + chunk_size]
                self._process_chunk(chunk)
                processed += len(chunk)

                # Optional: log progress
                self.env.cr.commit()  # Commit each chunk to avoid rollback

            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Success'),
                    'message': _('Imported %s rows successfully.', processed),
                    'type': 'success',
                    'sticky': False,
                }
            }

        except Exception as e:
            raise UserError(_("Error processing file: %s") % str(e))

    def _process_chunk(self, chunk):
        """
        Process each chunk of data.
        Example: Create records in a model.
        """
        txcurr = self.env['dms.txcurr']  # Replace with your model

        for _, row in chunk.iterrows():
            vals = {
                'ctc_id': row.get('ctc_id'),
                'sex': row.get('sex'),
                'hfr_code': row.get('hfr_code'),
                'facility_name': row.get('facility_name'),
            }
            txcurr.create(vals)