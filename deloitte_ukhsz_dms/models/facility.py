from odoo import fields, models, api, _
from odoo.exceptions import ValidationError
import requests
import json


class Facility(models.Model):
    '''Defining a facility model.'''

    _name = 'dms.facility'
    _description = 'Facility'

    name = fields.Char(string='Name', required=True)
    hfr_code = fields.Char(string='HFR CODE', required=True)
    region_id = fields.Many2one('bems.region', 'Region', required=True)
    council_id = fields.Many2one('bems.council', 'Council', required=True)
