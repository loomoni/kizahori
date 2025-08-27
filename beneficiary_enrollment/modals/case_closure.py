from odoo import models, fields

class CaseClosure(models.Model):
    _name = 'case.closure'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Case Closure'
    _rec_name = 'beneficiary_id'


    def submit_case_close(self):
        for record in self:
            record.state = 'close'
            if record.beneficiary_id:
                record.beneficiary_id.state = 'close'
        return True


    def button_case_cancelled(self):
        self.write({'state': 'cancel'})
        return True


    state = fields.Selection([
        ('draft', 'Draft'),
        ('close', 'Closed'),
        ('cancel', 'Cancel')
    ], default='draft', string="Status")
    beneficiary_id = fields.Many2one('beneficiary.profile', string='Beneficiary', required=True)
    reason = fields.Selection([
        ('died', 'Died'),
        ('relocated', 'Relocated'),
        ('noovc', 'Caregiver without Active OVC'),
        ('Other', 'Other'),
    ], string='Reason for Closure', required=True)
    # status = fields.Selection([
    #     ('closed', 'Closed'),
    # ], string='Status', required=True)
    closure_date = fields.Date(string='Closure Date')
    case_worker = fields.Char(string='Case Worker', related='beneficiary_id.ccw_id')
    comment = fields.Text(string='Comment')
