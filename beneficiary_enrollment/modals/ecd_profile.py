from odoo import models, fields, api


class EcdProfile(models.Model):
    _name = "ecd.profile"
    _description = "ECD Profile Header"

    @api.onchange('region_id')
    def _onchange_region_id(self):
        regions = []
        for region in self.region_id:
            regions.append(region.id)
        return {'domain': {'council_id': [('region_id', 'in', regions)]}}

    @api.onchange('council_id')
    def _onchange_council_id(self):
        councils = []
        for council in self.council_id:
            councils.append(council.id)
        return {'domain': {'ward_id': [('council_id', 'in', councils)]}}

    @api.onchange('ward_id')
    def _onchange_ward_id(self):
        wards = []
        for ward in self.ward_id:
            wards.append(ward.id)
        return {'domain': {'village_id': [('ward_id', 'in', wards)]}}

    # pick ccw based on ward location

    @api.onchange('ward_id')
    def _onchange_ccw_ward_id(self):
        wards = []
        for ward in self.ward_id:
            wards.append(ward.id)
        return {'domain': {'ccw_name': [('ward_id', 'in', wards)]}}


    # Header Information
    region_id = fields.Many2one("configuration.region", string="Region")
    council_id = fields.Many2one("configuration.council", string="Council")
    ward_id = fields.Many2one("configuration.ward", string="Ward")
    cso_name = fields.Many2one(comodel_name='res.users', string="Name of CSO")
    ccw_name = fields.Many2one(comodel_name='volunteer.profile', string="Name of CCW")
    phone_number = fields.Char(string="Phone Number")
    reporting_month = fields.Selection(
        [(str(m), str(m)) for m in range(1, 13)], string="Reporting Month"
    )
    reporting_year = fields.Char(string="Reporting Year")

    # One2many to child records
    line_ids = fields.One2many("ecd.profile.line", "profile_id", string="OVC Lines")



class EcdProfileLine(models.Model):
    _name = "ecd.profile.line"
    _description = "ECD Profile OVC Line"

    profile_id = fields.Many2one("ecd.profile", string="ECD Profile", ondelete="cascade")

    ovc_name = fields.Char(string="Name of OVC <8 Enrolled (ECD Target)")
    ovc_bid = fields.Char(string="OVC <8 BID")
    assessed_dev_milestones = fields.Selection(
        [('yes', 'Yes'), ('no', 'No')],
        string="Is OVC Assessed for Developmental milestones?"
    )
    developmental_delay = fields.Selection(
        [('yes', 'Yes'), ('no', 'No')],
        string="Any Developmental delay/Challenge?"
    )
    challenge_observed = fields.Selection([
        ('motor', 'Motor/Physical skill'),
        ('social', 'Social & Emotional skill'),
        ('language', 'Language & Communication Skills'),
        ('cognitive', 'Cognitive Skill')
    ], string="What Challenge Observed")
    referral_issued = fields.Selection(
        [('yes', 'Yes'), ('no', 'No')],
        string="Is Referral Issued?"
    )
    referral_outcome = fields.Selection([
        ('1', 'Completed'),
        ('2', 'Continue with follow service'),
        ('3', 'Not completed')
    ], string="Referral Outcome")
    comment = fields.Text(string="Comment")
    special_need_requirement = fields.Text(string="What Special Need Requirement if any")
    estimated_cost = fields.Float(string="Estimated Cost (TZS)")
    amount_raised = fields.Float(string="Amount Raised to Date (TZS)")
    fundraising_comment = fields.Text(string="Comment on Fund Raising")