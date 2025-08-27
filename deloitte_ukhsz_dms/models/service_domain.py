from odoo import fields, models, api, _
from odoo.exceptions import ValidationError
import requests
import json


class USSDMenu(models.Model):
    '''Defining a USSD Main Menu model.'''

    _name = 'dms.ussd.menu'
    _description = 'USSD Main Menu'

    name = fields.Char(string='Name', required=True)
    monthly_service = fields.Boolean(string='Monthly Services?', required=True, default=False)
    state = fields.Selection([
        ('active', 'Active'),
        ('inactive', 'Inactive')
    ], default='active', string="Status")
    services_ids = fields.One2many('dms.service.domain', 'ussd_menu_id', help="Related services domains")
    
    
class ServiceDomain(models.Model):
    '''Defining a Service Domain model.'''

    _name = 'dms.service.domain'
    _description = 'Service Main Menu'

    name = fields.Char(string='Name', required=True)
    service_beneficiary = fields.Selection([
        ('caregiver', 'Caregiver'),
        ('child', 'Child')

    ], string='Beneficiary Type', index=True, copy=False)
    state = fields.Selection([
        ('active', 'Active'),
        ('inactive', 'Inactive')
    ], default='active', string="Status")
    parent_id = fields.Many2one('dms.service.domain', 'Parent')
    service_subdomain_ids = fields.One2many('dms.service.subdomain', 'service_domain_id', help="Related sub domains")
    ussd_menu_id = fields.Many2one('dms.ussd.menu', 'Service Menu', required=True)

    @api.onchange('ussd_menu_id')
    def _on_change_school_region(self):
        return {'domain': {'parent_id': [('ussd_menu_id', '=', self.ussd_menu_id.id)]}}


class ServiceSubDomain(models.Model):
    '''Defining a service subdomain.'''

    _name = 'dms.service.subdomain'
    _description = 'Service sub domain'

    name = fields.Char(string='Service Name', required=True)
    service_code = fields.Integer(string='Service Code', required=True)
    is_eligible = fields.Boolean(string='Is Eligible')
    service_domain_id = fields.Many2one('dms.service.domain', 'Service Domain', required=True)
    state = fields.Selection([
        ('active', 'Active'),
        ('inactive', 'Inactive')], string='Status', index=True,
        copy=False, default='inactive')
    service_beneficiary = fields.Selection([
        ('All', 'All'),
        ('caregiver', 'Caregiver'),
        ('child', 'Child'),
        ('adolecents', 'Adolecents'),

    ], string='Beneficiary Type', index=True, copy=False)

    age = fields.Char(string='Age')
    sex = fields.Selection([
        ('M', 'Male'),
        ('F', 'Female'),
        ('All', 'All')

    ], string='Sex', index=True, copy=False)
    hiv_status = fields.Selection([
        ('positive', 'HIV Positive'),
        ('negative', 'All except HIV Positive'),
        ('All', 'All'),

    ], string='HIV status', index=True, copy=False)

    condition_formula = fields.Text(string="Python Code")
