import base64
import locale
from io import BytesIO

from odoo import fields, models, api, _


class HouseholdsProfile(models.Model):
    _name = 'households.profile'
    _description = 'House hold details'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Caregiver Name', required=False)
    caregiver_id = fields.Char(string='Caregiver ID', required=False)
    household_size = fields.Char(string='Household Size', required=False)
    village_id = fields.Many2one(comodel_name='configuration.village', string='Village')
    case_worker = fields.Char(string='Case worker', required=False)
    child_line_ids = fields.One2many(comodel_name="households.profile.child",
                                       inverse_name="household_id",
                                       string="House ID", required=False)




class HouseholdsProfileChild(models.Model):
    _name = 'households.profile.child'
    _description = 'House hold child line'

    beneficiary_id = fields.Char(string='Beneficiary ID', default='MRG/SIZ/OVC/00012')
    name = fields.Char(string='Name')
    sex = fields.Char(string='Sex')
    date_of_birth = fields.Char(string='DOB')
    household_id = fields.Many2one(comodel_name="households.profile", string="Household", readonly=True,
                                required=False)




    first_name = fields.Char(string='First name', required=False)
    middle_name = fields.Char(string='Middle name')
    last_name = fields.Char(string='Last name')
    child_name = fields.Char(string="Caregiver Name", compute="_compute_child_full_name", store=True)
    # sex = fields.Selection([('male', 'Male'), ('female', 'Female')], string='Sex')
    date_birth = fields.Integer(string='Date of Birth')
    birth_certificate = fields.Char(string='Birth Certificate')
    mvc_vulnerability = fields.Many2many(comodel_name="mvc.vulnerability", string='MVC Vulnerability')
    beneficiary_type = fields.Selection([('hei', 'HEI'), ('other', 'Others')], string='Type of Beneficiary')
    hei_id = fields.Char(string='HEI ID')
    ctc_id = fields.Char(string="CTC ID")
    child_school = fields.Selection([('no', 'No'), ('yes', 'Yes')], string='Child Attends School')
    primary_caregiver = fields.Selection(
        [('fathermother', 'Father Mother'), ('grandmotherfather', 'Grand fatherMother')],
        string='Child primary caregiver')
    case_opened = fields.Selection([('no', 'No'), ('yes', 'Yes')], string='Case Opened')
    child_details_id = fields.Many2one(comodel_name="beneficiary.enrollment", string="Beneficiary ID", required=False)
    risk_abuse = fields.Selection([('yessa', 'Yes, Sexual abuse'), ('yesea', 'Yes, emotion abuse'), ('yespa', 'Yes, physical abuse'), ('yese', 'Yes, exploitation'), ('yesn', 'Yes, neglect'), ('no', 'No')], string='Is the Child at risk of Abuse')
    risk_abuse_past_six_mont = fields.Selection([('yessa', 'Yes, Sexual abuse'), ('yesea', 'Yes, emotion abuse'), ('yespa', 'Yes, physical abuse'), ('yese', 'Yes, exploitation'), ('yesn', 'Yes, neglect'), ('no', 'No')], string='Child Abuse in past 6 month')
    household_member_over_fifteen = fields.Selection([('yessa', 'Yes, Sexual abuse'), ('yesea', 'Yes, emotion abuse'), ('yespa', 'Yes, physical abuse'), ('yese', 'Yes, exploitation'), ('yesn', 'Yes, neglect'), ('no', 'No')], string='Child Abuse in past 6 month')

    # FCAA
    birth_registration_certificate = fields.Selection(
        [('no', 'No'), ('yes', 'Yes')], string='Birth Certificate registered')
    certificate_number = fields.Char(string="Certificate Number")
    enrolled_school = fields.Selection([('no', 'Not, Currently enrolled'), ('yes', 'Yes, , Currently enrolled')],
                                       string='Enrolled in School')
    school_name = fields.Char(string="School Name")
    grade_level = fields.Many2one(comodel_name="grade.level", string='What Grade?')
    grade_level_old_school = fields.Many2one(comodel_name="grade.level", string='What Grade previous school?')
    children_type = fields.Selection(
        [('yes', 'Yes, in a club that meets at school'), ('yesout', 'Yes, in a club that meets outside the school'),
         ('no', 'Not in club'), ("don't", "Don't know")], string='Children type or Teen Club')
    last_two_weeks_health = fields.Selection([('yes', 'Yes'), ('no', 'No')], string="Daily activities", help="At any time in the last 2 weeks, has the child been too sick to participate in daily activities?At any time in the last 2 weeks, has the child been too sick to participate in daily activities?")

    # HIV Risk Assessment
    born_from_hiv_positive_mother = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No')
    ], string="Is the child born from/breastfed by HIV+ mother?", required=False)

    hei_card_number = fields.Char(string="HEI Card Number", required=False)

    rch_facility_name = fields.Char(string="RCH/Facility Name", required=False)

    tested_for_hiv = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No')
    ], string="Has the child ever tested for HIV?", required=False)

    last_test_time = fields.Selection([
        ('2_months', 'Two months (6-8 weeks)'),
        ('6_months', 'Six months'),
        ('9_months', 'Nine months'),
        ('12_months', 'Twelve months'),
    ], string="When was the last time child had an HIV test?", required=False)

    hiv_test_result = fields.Selection([
        ('positive', 'Positive'),
        ('negative', 'Negative'),
        ('unknown', 'Unknown')
    ], string="What were the results?", required=False)

    # Add other fields like ART status, linkage, etc., as needed

    # @api.constrains('rch_facility_name')
    # def _check_rch_facility_name(self):
    #     for record in self:
    #         if not record.rch_facility_name:
    #             raise ValidationError("RCH/Facility Name cannot be empty.")

    # VAC Screening

    physical_violence = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No')
    ], string="Physical violence", required=False)

    emotional_violence = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No')
    ], string="Emotional violence", required=False)

    sexual_violence = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No')
    ], string="Sexual violence", required=False)

    exploitation_violence = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No')
    ], string="Exploitation violence", required=False)

    feels_unsafe_at_home = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No')
    ], string="Do you/your child feel unsafe while at home?", required=False)

    fear_of_harm = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No')
    ], string="Are you/your child afraid someone might cause you/him or her harm?", required=False)

    suicidal_thoughts = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No')
    ], string="Have you/your child thought of harming yourself/himself or herself?", required=False)

    step = fields.Selection([
        ('screening', 'House Screening'),
        ('mvc', 'MVC Form'),
        ('fcaa', 'FCAA'),
        ('hiv', 'HIV Risk Assessment'),
        ('vac', 'VAC Screening'),
        ('child', 'Child Details'),
    ], default='mvc', string="Steps")
    step_history = fields.Char(default='mvc', string='MVC')  # Track visited steps

    @api.depends('first_name', 'middle_name', 'last_name')
    def _compute_child_full_name(self):
        for record in self:
            names = filter(None, [record.first_name, record.middle_name, record.last_name])
            record.child_name = " ".join(names)


    def button_next(self):
        self.write({'step': 'mvc'})
        return True

    def button_next_child(self):
        self.write({'step': 'child'})
        return True

    def button_screening(self):
        self.write({'step': 'screening'})
        return True

    def _update_step(self, new_step):
        if new_step not in self.step_history.split(','):
            self.step_history += ',' + new_step
        self.write({'step': new_step})

    def action_show_mvc(self):
        self._update_step('mvc')

    def action_show_fcaa(self):
        self._update_step('fcaa')

    def action_show_hiv(self):
        self._update_step('hiv')

    def action_show_vac(self):
        self._update_step('vac')

