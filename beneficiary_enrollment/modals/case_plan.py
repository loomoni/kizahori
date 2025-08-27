from pkg_resources import require

from odoo import models, fields, api


class CasePlan(models.Model):
    _name = 'case.plan'
    _description = 'Case Plan'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'beneficiary_name'

    state = fields.Selection([
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
    ], default='draft')
    beneficiary_id = fields.Many2one(comodel_name="children.registration.details", string='Beneficiary', required=True)
    beneficiary_name = fields.Char(string="beneficiary_id.first_name", store=True)
    case_plan_line_ids = fields.One2many(comodel_name="case.plan.lines",
                                            inverse_name="case_plan_id",
                                            string="Case plan Details", required=False)



    def submit_case(self):
        self.write({'state': 'submitted'})
        return True

    def set_to_draft(self):
        self.write({'state': 'draft'})
        return True


class CasePlanLines(models.Model):
    _name = 'case.plan.lines'
    _description = 'Case Plan lines'



    planned_service_date = fields.Date(string='Planned service start Date')
    attachments = fields.Many2many('ir.attachment', string='Attachments')
    case_plan_id = fields.Many2one(comodel_name="case.plan", string="Case Plan", required=False)
