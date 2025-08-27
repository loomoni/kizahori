from odoo import fields, models, api, _
from odoo.exceptions import ValidationError


class FinancialYear(models.Model):
    '''Defining a financial year.'''

    _name = 'dms.financial.year'
    _description = 'Financial Year'
    # _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Name', required=True)
    start_date = fields.Date(string="Start Date")
    end_date = fields.Date(string="End Date")
    state = fields.Selection([
        ('draft', 'Draft'),
        ('running', 'Running'),
        ('done', 'Done')], string='Status', index=True, readonly=True,
        copy=False, default='draft',
        track_visibility="onchange")
    financial_quarters_ids = fields.One2many('financial.year.quoter', 'financial_year_id', help="Related quarters")

    @api.model
    def get_current(self):
        year = self.search([('state', '=', 'running')], limit=1)
        return year.name

    def button_send(self):
        self.sudo().write({
            'state': 'running',
        })


class FinancialYearQuoter(models.Model):
    '''Defining a financial year.'''

    _name = 'financial.year.quoter'
    _description = 'Financial Year Quoters'

    name = fields.Char(string='Quoter', required=True)
    start_date = fields.Date(string="Start Date")
    end_date = fields.Date(string="End Date")
    financial_year_id = fields.Many2one('dms.financial.year', 'Financial Year', required=True)
    state = fields.Selection([
        ('draft', 'Draft'),
        ('running', 'Running'),
        ('done', 'Done')], string='Status', index=True,
        copy=False, default='draft')

    def get_current(self):
        period = self.env['financial.year.quoter'].search([('state', '=', 'running')], limit=1)
        return period.name












