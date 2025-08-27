# models/beneficiary_profile.py
from tokenize import String

from odoo import models, fields, api


class BeneficiaryProfile(models.Model):
    _name = 'beneficiary.profile'
    _description = 'Beneficiary Profile (Final Result)'
    _rec_name = 'bid'

    # Fields from beneficiary.enrollment
    state = fields.Selection([
        ('active', 'Active'),
        ('no', 'No Active'),
        ('close', 'Closed')
    ], default='active', string="Program Status")
    council_id = fields.Many2one(comodel_name='configuration.council', string='Council', required=False)
    ward_id = fields.Many2one(comodel_name='configuration.ward', string='Ward', required=False)
    village_id = fields.Many2one(comodel_name='configuration.village', string='Village')
    bid = fields.Char(string="BID")
    name = fields.Char(string='Name')
    short_bid = fields.Char(string='Short BID')
    date_birth = fields.Date(string="DOB")
    sex = fields.Char(string="Sex")
    platform = fields.Char(string="Platform")
    current_program = fields.Char(string="Current Program")
    category = fields.Char(string="Category")
    hes_category = fields.Char(string="HES Category")
    enrl_ovc_program = fields.Char(string="Enroll OVC Program")
    type = fields.Char(string="Type")
    ctc_id = fields.Char(string="CTC ID")
    hei_id = fields.Char(string="HEI ID")
    caregiver_bid = fields.Char(string="Caregiver BID")
    enrollment_date = fields.Date(string="Enrollment Date")
    ccw_id = fields.Char(string='Reg CCW')



    council_name = fields.Char(string='Council', required=False)
    ward = fields.Char(string="Ward")
    village = fields.Char(string="Village")

    age = fields.Integer(string="Age")



    caregiver_phone = fields.Char()
    caregiver_age = fields.Char()
    # caregiver_name = fields.Char()
    caregiver_location = fields.Char()
    # caregiver_relationship = fields.Char()
    # caregiver_phone = fields.Char()
    caregiver_relationship = fields.Selection([
        ('mother', 'Mother'),
        ('father', 'Father'),
        ('guardian', 'Guardian'),
        ('other', 'Other')
    ], string="Relationship")
    # caregiver_location = fields.Char()
    region_id = fields.Many2one('configuration.region', string="Region")
    # district_id = fields.Many2one('configuration.district', string="District")
    # ward_id = fields.Many2one('res.ward', string="Ward")

    # Fields from children.registration.details

    middle_name = fields.Char()
    last_name = fields.Char()
    gender = fields.Selection([('male', 'Male'), ('female', 'Female')])

    birth_certificate = fields.Char()
    mvc_vulnerability = fields.Many2many('mvc.vulnerability', string='MVC Vulnerability')
    beneficiary_type = fields.Selection([('hei', 'HEI'), ('other', 'Others')])


    child_school = fields.Selection([('no', 'No'), ('yes', 'Yes')])
    primary_caregiver = fields.Selection([
        ('fathermother', 'Father Mother'),
        ('grandmotherfather', 'Grand fatherMother')
    ])
    case_opened = fields.Selection([('no', 'No'), ('yes', 'Yes')])
    risk_abuse = fields.Selection([
        ('yessa', 'Yes, Sexual abuse'), ('yesea', 'Yes, emotion abuse'),
        ('yespa', 'Yes, physical abuse'), ('yese', 'Yes, exploitation'),
        ('yesn', 'Yes, neglect'), ('no', 'No')
    ])
    risk_abuse_past_six_mont = fields.Selection([
        ('yessa', 'Yes, Sexual abuse'), ('yesea', 'Yes, emotion abuse'),
        ('yespa', 'Yes, physical abuse'), ('yese', 'Yes, exploitation'),
        ('yesn', 'Yes, neglect'), ('no', 'No')
    ])
    household_member_over_fifteen = fields.Selection([
        ('yessa', 'Yes, Sexual abuse'), ('yesea', 'Yes, emotion abuse'),
        ('yespa', 'Yes, physical abuse'), ('yese', 'Yes, exploitation'),
        ('yesn', 'Yes, neglect'), ('no', 'No')
    ])
    birth_registration_certificate = fields.Selection([('no', 'No'), ('yes', 'Yes')])
    certificate_number = fields.Char()
    enrolled_school = fields.Selection([('no', 'Not, Currently enrolled'), ('yes', 'Yes, , Currently enrolled')])
    school_name = fields.Char()
    grade_level = fields.Many2one('grade.level')
    grade_level_old_school = fields.Many2one('grade.level')
    children_type = fields.Selection([
        ('yes', 'Yes, in a club that meets at school'),
        ('yesout', 'Yes, in a club that meets outside the school'),
        ('no', 'Not in club'),
        ("don't", "Don't know")
    ])
    last_two_weeks_health = fields.Selection([('yes', 'Yes'), ('no', 'No')])

    born_from_hiv_positive_mother = fields.Selection([('yes', 'Yes'), ('no', 'No')])
    hei_card_number = fields.Char()
    rch_facility_name = fields.Char()
    tested_for_hiv = fields.Selection([('yes', 'Yes'), ('no', 'No')])
    last_test_time = fields.Selection([
        ('2_months', 'Two months (6-8 weeks)'),
        ('6_months', 'Six months'),
        ('9_months', 'Nine months'),
        ('12_months', 'Twelve months')
    ])
    hiv_test_result = fields.Selection([
        ('positive', 'Positive'), ('negative', 'Negative'), ('unknown', 'Unknown')
    ])

    physical_violence = fields.Selection([('yes', 'Yes'), ('no', 'No')])
    emotional_violence = fields.Selection([('yes', 'Yes'), ('no', 'No')])
    sexual_violence = fields.Selection([('yes', 'Yes'), ('no', 'No')])
    exploitation_violence = fields.Selection([('yes', 'Yes'), ('no', 'No')])
    feels_unsafe_at_home = fields.Selection([('yes', 'Yes'), ('no', 'No')])
    fear_of_harm = fields.Selection([('yes', 'Yes'), ('no', 'No')])
    suicidal_thoughts = fields.Selection([('yes', 'Yes'), ('no', 'No')])

    service_count = fields.Integer(
        string="Services",
        compute="_compute_service_count"
    )

    @api.depends('bid')
    def _compute_service_count(self):
        for rec in self:
            rec.service_count = self.env['dms.reported.services'].search_count([('bid', '=', rec.bid)])


    # def action_reported_services(self):
    #     """ Open related reported services """
    #     self.ensure_one()
    #     return {
    #         'name': 'Reported Services',
    #         'type': 'ir.actions.act_window',
    #         'res_model': 'dms.reported.services',
    #         'view_mode': 'tree,form',
    #         'domain': [('bid', '=', self.bid)],
    #         'context': {'default_bid': self.bid},
    #     }


    _sql_constraints = [
        ('unique_ctc_id', 'unique(ctc_id)', 'CTC ID must be unique!'),
        ('unique_hei_id', 'unique(hei_id)', 'HEI ID must be unique!'),
        ('bid_unique', 'unique(bid)', 'The BID must be unique!'),
    ]

