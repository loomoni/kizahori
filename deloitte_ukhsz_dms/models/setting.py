from odoo import fields, models, api, _
from odoo.exceptions import ValidationError
import requests
import json


class Partner(models.Model):
    '''Defining a Partner model.'''

    _name = 'dms.partner'
    _description = 'Implementing Partner'

    name = fields.Char(string='Partner Name', required=True)
