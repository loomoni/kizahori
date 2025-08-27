from odoo import models, fields

class HeiProfile(models.Model):
    _name = 'kh_sza.hei_profile'
    _description = 'HEI Profile Summary'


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
        'kh_sza.hei_profile.lines', 'profile_id', string="HEI Profiles"
    )



class HeiProfileLines(models.Model):
    _name = 'kh_sza.hei_profile.lines'
    _description = 'HEI Profile Line'

    profile_id = fields.Many2one('kh_sza.hei_profile', string="Profile", ondelete="cascade")

    hei_ctc_id = fields.Many2one(comodel_name="dms.txcurr", string="HEI CTC ID")
    mother_ctc_id = fields.Char(string="Mother CTC ID")
    hei_dob = fields.Date(string="HEI Date of Birth", related="hei_ctc_id.dob")
    hei_sex = fields.Char(string="HEI Sex", related="hei_ctc_id.sex")
    # hei_sex = fields.Selection([
    #     ('male', 'Male'),
    #     ('female', 'Female'),
    #     ('other', 'Other')
    # ], string="HEI Sex", related="hei_ctc_id.sex")
    date_started_art = fields.Date(string="Date HEI Started ART")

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
    hei_enrolled = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No')
    ], string="HEI Enrolled in KH-SZA?")
    date_enrolled = fields.Date(string="Date HEI Enrolled in KH-SZA Project")
    beneficiary_id = fields.Char(string="Beneficiary ID")
