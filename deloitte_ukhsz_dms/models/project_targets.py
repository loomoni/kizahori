from odoo import fields, models, api, _
from odoo.exceptions import ValidationError


class Target(models.Model):
    '''Defining a target.'''

    _name = 'dms.target'
    _description = 'Target'
    # _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Name', required=True)
    zone_id = fields.Many2one('configuration.zone', 'Zone', required=True)
    region_id = fields.Many2one('configuration.region', 'Region', required=True)
    council_id = fields.Many2one('configuration.council', 'Region', required=True)
    financial_year_id = fields.Many2one('dms.financial.year', 'Financial Year', required=True)
    beneficiary_group_type = fields.Selection([
        ('OVC_SERV_COMP', 'OVC SERV COMP'),
        ('CLHIV', 'CLHIV'),
        ('PWLHIV', 'PWLHIV'),
        ('TXCURR', 'TXCURR'),
        ('OVC_HIVSTAT', 'OVC_HIVSTAT(<18)'),
        ('HEI', 'HEI')], string='Status', index=True,
        copy=False,)
    target = fields.Integer(string='Target', required = True)












