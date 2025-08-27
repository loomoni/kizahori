from odoo import models, fields, _, api
from odoo.tools.populate import compute


class VolunteerProfile(models.Model):
    _name = 'volunteer.profile'
    _description = 'Volunteer Profile'
    _inherit = ['mail.thread', 'mail.activity.mixin']


    @api.onchange('zone_id')
    def _onchange_zone_id(self):
        zones = []
        for zone in self.zone_id:
            zones.append(zone.id)
        return {'domain': {'region_id': [('zone_id', 'in', zones)]}}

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
    #
    # @api.onchange('ward_id')
    # def _onchange_ward_id(self):
    #     wards = []
    #     for ward in self.ward_id:
    #         wards.append(ward.id)
    #     return {'domain': {'village_id': [('ward_id', 'in', wards)]}}
    #


    def _compute_volunteer_id(self):
        for rec in self:
            # if not rec.region_id or not rec.council_id:
            #     raise ValueError("Region and Council must be selected before saving.")

            region_code = (rec.region_id.region or '')[:3].upper()
            council_code = (rec.council_id.council or '')[:3].upper()

            # Search for all existing non-null beneficiary_id entries
            existing_volunteers = self.search([
                ('volunteer_id', '!=', False)
            ])

            # Extract numbers from existing IDs, e.g., RUV/MDB/CG/00023 → 23
            max_number = 0
            for v in existing_volunteers:
                try:
                    last_part = v.volunteer_id.split('/')[-1]
                    number = int(last_part)
                    max_number = max(max_number, number)
                except Exception:
                    continue

            next_number = str(max_number + 1).zfill(5)
            rec.volunteer_id = f"{region_code}/{council_code}/CCW/{next_number}"
            rec.volunteer_number = next_number
        return True

    state = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('deactivated', 'Deactivated'),
    ], string="Status", default='active', tracking=True)

    first_name = fields.Char(string="First Name")
    middle_name = fields.Char(string="Middle Name")
    last_name = fields.Char(string="Last Name")
    sex = fields.Selection([('male', 'Male'), ('female', 'Female')], string="Sex")
    year_of_birth = fields.Char(string="Year of birth")
    name = fields.Char(string="Name", compute='_compute_volunteer_name',)
    volunteer_id = fields.Char(string="Volunteer ID", compute='_compute_volunteer_id', store=True, required=False)
    # volunteer_id = fields.Char(string="Volunteer ID")
    volunteer_number = fields.Char(string="Volunteer Number")
    education_level = fields.Selection([
        ('none', 'None'),
        ('primary', 'Primary'),
        ('secondary', 'Secondary'),
        ('college', 'College'),
        ('university', 'University'),
    ], string="Education Level")

    zone_id = fields.Many2one(comodel_name='configuration.zone', string="Zone")
    region_id = fields.Many2one(comodel_name='configuration.region', string="Region")
    council_id = fields.Many2one(comodel_name='configuration.council', string="Council")
    ward_id = fields.Many2one(comodel_name="configuration.ward", string="Ward")
    # village_id = fields.Many2one('configuration.village', string="Residence")
    nin_voter_id = fields.Char(string="NIN/Voter ID")
    registration_type = fields.Selection([
        ('new', 'New CCW'),
        ('served_kizazi', 'Served Kizazi Kipya'),
        ('served_pamoja', 'Served Pamoja Tuwaelewe'),
    ], string="Registration type")

    volunteer_type = fields.Selection([
        ('case_community_worker', 'Case Community Worker (CCW)'),
        ('livelihood_Volunteer', 'Livelihood Volunteer (LV)'),
    ], string="Volunteer type")

    ussd_pin = fields.Char(string="USSD PIN", required=True)
    phone_number = fields.Char(string="Phone Number", required=True)
    mobile_operator = fields.Selection([
        ('vodacom', 'Vodacom'),
        ('airtel', 'Airtel'),
        ('ttcl', 'TTCL'),
        ('halotel', 'Halotel'),
        ('tigo', 'Tigo'),
    ], string="Mobile operator")

    has_mobile_money = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No')
    ], string="Has mobile money subscription")

    # @api.depends('first_name', 'last_name')
    # def _compute_volunteer_name(self):
    #     for record in self:
    #         names = filter(None, [record.first_name,record.last_name])
    #         record.name = " ".join(names)

    @api.depends('first_name', 'last_name', 'volunteer_number')
    def _compute_volunteer_name(self):
        for record in self:
            names = filter(None, [record.first_name, record.last_name])
            full_name = " ".join(names)
            if record.volunteer_number:
                record.name = f"{full_name} ({record.volunteer_number})"
            else:
                record.name = full_name





