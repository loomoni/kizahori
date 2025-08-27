from odoo import models, fields, api


class ClhivProfile(models.Model):
    _name = 'kh_sza.clhiv_profile'
    _description = 'CLHIV Profile Summary'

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


    # @api.onchange('region')
    # def _onchange_region_id(self):
    #     regions = []
    #     for region in self.region:
    #         regions.append(region.id)
    #     return {'domain': {'council': [('region', 'in', regions)]}}
    #
    # @api.onchange('council_id')
    # def _onchange_council_id(self):
    #     councils = []
    #     for council in self.council_id:
    #         councils.append(council.id)
    #     return {'domain': {'ward_id': [('council_id', 'in', councils)]}}
    # #
    # @api.onchange('ward_id')
    # def _onchange_ward_id(self):
    #     wards = []
    #     for ward in self.ward_id:
    #         wards.append(ward.id)
    #     return {'domain': {'village_id': [('ward_id', 'in', wards)]}}


    # General info
    region = fields.Many2one(comodel_name='configuration.region', string="Region")
    council = fields.Many2one(comodel_name='configuration.council', string="Council")
    ward = fields.Many2one(comodel_name='configuration.ward', string="Ward")
    facility = fields.Char(string="Facility")
    clinical_ip_name = fields.Char(string="Clinical IP’s Name")
    reporting_month_year = fields.Char(string="Reporting Month/Year")

    # Focal person
    focal_person_name = fields.Char(string="KH-SZA Focal Person Name")
    focal_person_title = fields.Char(string="Focal Person Title")
    focal_person_contact = fields.Char(string="Focal Person Contact Number")

    # One2many to CLHIV profiles
    line_ids = fields.One2many(
        'kh_sza.clhiv_profile.lines', 'profile_id', string="CLHIV Profiles"
    )


class ClhivProfileLines(models.Model):
    _name = 'kh_sza.clhiv_profile.lines'
    _description = 'CLHIV Profile Line'

    profile_id = fields.Many2one('kh_sza.clhiv_profile', string="Profile", ondelete="cascade")

    # clhiv_ctc_id = fields.Char(string="CLHIV CTC ID")
    clhiv_ctc_id = fields.Many2one(comodel_name="dms.txcurr", string="CLHIV CTC ID")
    clhiv_dob = fields.Date(string="CLHIV Date of Birth")
    clhiv_sex = fields.Selection([
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other')
    ], string="CLHIV Sex")
    date_started_art = fields.Date(string="Date CLHIV Started ART")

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
    clhiv_enrolled = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No')
    ], string="CLHIV Enrolled in KH-SZA?")
    date_enrolled = fields.Date(string="Date CLHIV Enrolled in KH-SZA Project")
    beneficiary_id = fields.Char(string="Beneficiary ID")
