from odoo import fields, models, _


class AccessDB(models.Model):
    '''Defining a client model.'''

    _name = 'dms.access.db'
    _description = 'Access DB'
    _rec_name = 'hfr_code'

    def upload_data(self):
        wizard = self.env['import.access.wiz'].create({
            'reporting_id': self.id
        })
        return {
            'name': _('Upload CTC2 Database export file'),
            'type': 'ir.actions.act_window',
            'res_model': 'import.access.wiz',
            'view_mode': 'form',
            'res_id': wizard.id,
            'target': 'new'
        }
    uploaded_date = fields.Date(string="Uploaded date")
    hfr_code = fields.Char(string='HFR CODE', compute='get_facility_hfr_code')
    uploaded_clients_ids = fields.One2many('dms.client', 'reporting_id',help="Related reported clients")
    uploaded_visits_ids = fields.One2many('dms.client.visit', 'reporting_id',help="Related reported visits")
    uploaded_appointments_ids = fields.One2many('dms.client.appointment', 'reporting_id',help="Related reported appointments")
    uploaded_tests_ids = fields.One2many('dms.client.test', 'reporting_id',help="Related reported tests")
    uploaded_hei_ids = fields.One2many('dms.hei', 'reporting_id',help="Related reported tests")

    def get_facility_hfr_code(self):
        facility = self.env['dms.client.facility'].search([('reporting_id', '=', self.id)])
        self.hfr_code = facility.HFRCode

