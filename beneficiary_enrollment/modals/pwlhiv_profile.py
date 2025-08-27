from odoo import models, fields

class PwlhivProfile(models.Model):
    _name = 'kh_sza.pwlhiv_profile'
    _description = 'PWLHIV Profile Summary'

    def button_offer_accepted(self):
        self.write({'state': 'accept'})
        return True

    def button_offer_rejected(self):
        self.write({'state': 'reject'})
        return True

    def button_offer_cancelled(self):
        self.write({'state': 'cancel'})
        return True

    state = fields.Selection([
        ('draft', 'Draft'),
        ('accept', 'Accepted'),
        ('reject', 'Rejected'),
        ('cancel', 'Canceled'),
    ], string="Status", default='draft', tracking=True)

    region = fields.Many2one(comodel_name='configuration.region', string="Region")
    council = fields.Many2one(comodel_name='configuration.council', string="Council")
    ward = fields.Many2one(comodel_name='configuration.ward', string="Ward")
    facility = fields.Char(string="Facility")
    clinical_ip_name = fields.Char(string="Clinical IP’s Name")
    reporting_month_year = fields.Char(string="Reporting Month/Year")

    focal_person_name = fields.Char(string="KH-SZA Focal Person Name")
    focal_person_title = fields.Char(string="Focal Person Title")
    focal_person_contact = fields.Char(string="Focal Person Contact Number")

    line_ids = fields.One2many(
        'kh_sza.pwlhiv_profile.lines', 'profile_id', string="PWLHIV Profiles"
    )



class PwlhivProfileLines(models.Model):
    _name = 'kh_sza.pwlhiv_profile.lines'
    _description = 'PWLHIV Profile Line'

    profile_id = fields.Many2one('kh_sza.pwlhiv_profile', string="Profile", ondelete="cascade")

    pwlhiv_ctc_id = fields.Char(string="PWLHIV CTC ID")
    pwlhiv_dob = fields.Date(string="PWLHIV Date of Birth")
    pwlhiv_sex = fields.Selection([
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other')
    ], string="PWLHIV Sex")
    date_started_art = fields.Date(string="Date PWLHIV Started ART")

    ccw_name = fields.Char(string="Name of CCW")
    ccw_contact = fields.Char(string="CCW Contact Number")
    ccw_id = fields.Char(string="CCW ID")

    accepted_enrollment = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No')
    ], string="Accepted Enrollment into KH-SZA?")

    reason_unsuccessful = fields.Selection([
        ('refused', 'Refused'),
        ('not_in_area', 'Not in KH-SZA’s Attachment Area'),
        ('already_enrolled', 'Already Enrolled in KH-SZA'),
        ('other', 'Other Reason')
    ], string="Reason for Unsuccessful Enrollment")

    other_reason = fields.Char(string="Other Reason (Specify)")
    pwlhiv_enrolled = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No')
    ], string="PWLHIV Enrolled in KH-SZA?")
    date_enrolled = fields.Date(string="Date PWLHIV Enrolled in KH-SZA Project")
    beneficiary_id = fields.Char(string="Beneficiary ID")
