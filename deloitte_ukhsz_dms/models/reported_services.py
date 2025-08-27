from odoo import fields, models, api, _
from odoo.exceptions import ValidationError
import requests
import json

#
# class ReportedServices(models.Model):
#     '''Defining a Reported service model.'''
#
#     _name = 'dms.reported.service'
#     _description = 'Services'
#
#     bid = fields.Many2one('beneficiary.profile', string="Beneficiary")
#     name = fields.Char("Beneficiary Name")
#     # bid = fields.Char(string="Beneficiary ID")
#     reporting_date = fields.Date('Reporting Date')
#     visit_date = fields.Date('Visit Date')
#     service_id = fields.Integer('Service ID')
#     service_category = fields.Char('Service Category')
#     value = fields.Integer('Value')
#     referral_number = fields.Char('Referral Number')
#     referral_site_id = fields.Integer('Referral Site ID')
#     referral_feedback_date = fields.Date('Referral Feedback date')
#     referral_completed = fields.Char('Referral Completed')
#     followup_needed = fields.Char('Follow up needed')
#     followup_date = fields.Date('Follow up date')
#     ccw_id = fields.Char('CCW ID')
#     ccw_phone = fields.Char('CCW Phone')
#     service_detail = fields.Char('Service Details')
#     village_id = fields.Many2one('configuration.village', string='Village', required=False)
#     ward_id = fields.Many2one('configuration.ward', string='Ward', required=False)
#     council_id = fields.Many2one('configuration.council', string='Council', required=False)
#     region_id = fields.Many2one('configuration.region', string='Region', required=False)



class ReportedService(models.Model):
    _name = 'dms.reported.services'
    _description = 'Reported Service'
    _order = 'id DESC'

    bid = fields.Many2one('beneficiary.profile', string="Beneficiary")
    name = fields.Char("Beneficiary Name")
    service_category = fields.Char("Service Category")
    service_detail = fields.Char("Service Detail")
    ccw_phone = fields.Char("CCW Phone")
    service_id = fields.Char("Session ID")
    reporting_date = fields.Date('Reporting Date', default=fields.Date.context_today)

    session_id = fields.Char("Session ID")
    phone_number = fields.Char("Phone Number")
    pin = fields.Char("PIN")
    service = fields.Char("Selected Service")
    ovc_id = fields.Char("OVC ID")
    assessed = fields.Selection([('yes', 'Yes'), ('no', 'No')])
    status = fields.Selection([('positive', 'Positive'), ('negative', 'Negative/Unknown'), ('refuse', 'Refuse')])
    tested = fields.Selection([('yes', 'Yes'), ('no', 'No'), ('unknown', 'Unknown'), ('refused', 'Refused')])
    results = fields.Selection([('positive', 'Positive'), ('negative', 'Negative'), ('unknown', 'Unknown'), ('refused', 'Refused')])
    last_test = fields.Selection([('within_6', 'Within 6 months'), ('over_6', 'Over 6 months')])

