from odoo import fields, models, api, _
from odoo.exceptions import ValidationError
import requests
import json


class Services(models.Model):
    '''Defining a service model.'''

    _name = 'dms.service'
    _description = 'Services'

    name = fields.Char(string='Name', stored=False)
    indicator_id = fields.Many2one('dms.indicator', string='Indicator', ondelete='restrict', required=True)
    group_id = fields.Many2one('dms.service.group', string='Service Group', ondelete='restrict', required=True)
    form_type_id = fields.Many2one('dms.service.form', string='Service Form', ondelete='restrict', required=True)
    program_id = fields.Many2one('dms.service.program', string='Service Program', ondelete='restrict', required=True)
    delivery_mechanism_id = fields.Many2one('dms.delivery.mechanism', string='Delivery Mechanism', ondelete='restrict',required=True)
    service_beneficiary = fields.Selection([
        ('All', 'All'),
        ('Caregiver', 'Caregiver'),
        ('Child', 'Child'),
        ('Adolecents', 'Adolecents'),

    ], string='Beneficiary Type', index=True, copy=False)

    age = fields.Char(string='Age')
    subcategory_id = fields.Char(string='Sub category')
    previous_service_id = fields.Char(string='Service ID')
    sex = fields.Selection([
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('All', 'All')

    ], string='Sex', index=True, copy=False)
    hiv_status = fields.Selection([
        ('HIV Positive', 'HIV Positive'),
        ('All except HIV Positive', 'All except HIV Positive'),
        ('All', 'All'),

    ], string='HIV status', index=True, copy=False)
    service_eligibility = fields.Selection([
        ('Eligible', 'Eligible'),
        ('Not eligible', 'Not eligible')

    ], string='Service Eligibility', index=True, copy=False)
    domain = fields.Selection([
        ('Healthy', 'Healthy'),
        ('Safe', 'Safe'),
        ('Schooled', 'Schooled'),
        ('Stable', 'Stable'),

    ], string='Service Domain', index=True, copy=False)

    user_category = fields.Selection([
        ('Caregiver', 'Caregiver'),
        ('OVC', 'OVC'),
        ('All', 'All'),

    ], string='Service user group', index=True, copy=False)


class DeliveryMechanism(models.Model):
    '''Defining a Mechanism model.'''

    _name = 'dms.delivery.mechanism'
    _description = 'Delivery Mechanism'

    name = fields.Char(string='Name', required=True)


class Indicator(models.Model):
    '''Defining a indicator model.'''

    _name = 'dms.indicator'
    _description = 'Indicators'

    name = fields.Char(string='Name', required=True)


class ServiceGroup(models.Model):
    '''Defining a service group model.'''

    _name = 'dms.service.group'
    _description = 'Groups'

    name = fields.Char(string='Name', required=True)


class ServiceForm(models.Model):
    '''Defining a service form model.'''

    _name = 'dms.service.form'
    _description = 'Forms'

    name = fields.Char(string='Name', required=True)

class ServiceProgram(models.Model):
    '''Defining a service program model.'''

    _name = 'dms.service.program'
    _description = 'Programs'

    name = fields.Char(string='Name', required=True)


class BeneficiaryService(models.Model):
    '''Defining a service of beneficiaries model.'''

    _name = 'dms.beneficiary.service'
    _description = 'Beneficiary Services'

    name = fields.Char(string='Name', required=True)
    bid = fields.Char(string='Name', required=True)
    service_id = fields.Many2one('dms.service', string='Service', ondelete='restrict',required=True)
