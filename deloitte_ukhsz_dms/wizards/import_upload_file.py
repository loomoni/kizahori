
from odoo import fields, models


class ImportFileWiz(models.TransientModel):
    _name = 'import.file.wiz'

    import_file = fields.Binary('Upload File')
    filename = fields.Char('Filename')

    file_id = fields.Many2one('dms.file.upload', 'Uploading File')
    attachment_id = fields.Many2one(
        'ir.attachment', string="Data",
        help="Used to access datas without search function")

    def upload_file(self):
        print('test')







