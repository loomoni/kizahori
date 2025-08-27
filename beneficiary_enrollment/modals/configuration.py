import base64
import locale
from io import BytesIO

from odoo import fields, models, api, _


class ConfigurationCountry(models.Model):
    _name = 'configuration.country'
    _description = 'Configuration Country'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'country'

    country = fields.Char(string='Country', required=True)
    zone_line_ids = fields.One2many(comodel_name="configuration.zone",
                                    inverse_name="country_id",
                                    string="Zone ID", required=False)


class ConfigurationZone(models.Model):
    _name = 'configuration.zone'
    _description = 'Configuration Zone'
    _rec_name = 'zone'

    zone = fields.Char(string='Zone')
    country_id = fields.Many2one(comodel_name="configuration.country", string="Country", readonly=True,
                                 required=False)


class ConfigurationRegion(models.Model):
    _name = 'configuration.region'
    _description = 'Configuration Council'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'region'

    region = fields.Char(string='Region', required=True)
    zone_id = fields.Many2one(comodel_name='configuration.zone', string='Zone', required=True)
    council_line_ids = fields.One2many(comodel_name="configuration.council",
                                       inverse_name="region_id",
                                       string="Region ID", required=False)


    # def action_confirm_region(self):
    #     Location = self.env['configuration.location']
    #     for region in self:
    #         for council in region.council_line_ids:
    #             Location.create({
    #                 'region': region.region,
    #                 'employee_id': region.employee_id.id,
    #                 'council': council.council,
    #             })


class ConfigurationCouncil(models.Model):
    _name = 'configuration.council'
    _description = 'Configuration Council'
    _rec_name = 'council'

    council = fields.Char(string='Council')
    region_id = fields.Many2one(comodel_name="configuration.region", string="Region", readonly=True,
                                required=False)



class ConfigurationWard(models.Model):
    _name = 'configuration.ward'
    _description = 'Configuration ward'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'ward'

    @api.onchange('region_id')
    def _onchange_region_id(self):
        regions = []
        for region in self.region_id:
            regions.append(region.id)
        return {'domain': {'council_id': [('region_id', 'in', regions)]}}

    ward = fields.Char(string='Ward', required=True)
    region_id = fields.Many2one(comodel_name='configuration.region', string='Region', required=True)
    council_id = fields.Many2one(comodel_name='configuration.council', string='Council', required=True)
    village_line_ids = fields.One2many(comodel_name="configuration.village",
                                       inverse_name="ward_id",
                                       string="Region ID", required=False)


class ConfigurationVillage(models.Model):
    _name = 'configuration.village'
    _description = 'Configuration Council'
    _rec_name = 'village'

    village = fields.Char(string='Village/Street')
    village_uid = fields.Char(string='Village uid')
    ward_id = fields.Many2one(comodel_name="configuration.ward", string="Ward", readonly=True,
                              required=False)


class HouseholdIncomeSource(models.Model):
    _name = 'household.income.source'
    _description = 'Income Source'

    name = fields.Char(string="Income Source")


class MvcVulnerability(models.Model):
    _name = 'mvc.vulnerability'
    _description = 'Mvc Vulnerability'

    name = fields.Char(string="Mvc Vulnerability")


class GradeLevel(models.Model):
    _name = 'grade.level'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Grade Level'

    name = fields.Char(string="Grade Level")


class HouseHoldingVulnerability(models.Model):
    _name = 'house.holding.vulnerability'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'House Holding Vulnerability'

    name = fields.Char(string="House holding Vulnerability")


class PrimaryCaregiverVulnerability(models.Model):
    _name = 'primary.caregiver.vulnerability'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Primary Caregiver Vulnerability'

    name = fields.Char(string="Primary Caregiver Vulnerability")


class MobileServices(models.Model):
    _name = 'mobile.services'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Mobile'

    name = fields.Char(string="Mobile Services")



class LivestockType(models.Model):
    _name = 'livestock.type'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Livestock'

    name = fields.Char(string="Livestock Type")


class TransportType(models.Model):
    _name = 'transport.type'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Transport'

    name = fields.Char(string="Transport Type")


class HomeUtilities(models.Model):
    _name = 'home.utilities'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Home'

    name = fields.Char(string="Home Utilities")


class DropoutSchool(models.Model):
    _name = 'schooldrop.reason'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'School'

    name = fields.Char(string="Dropout School reasons")

class RiskAbuse(models.Model):
    _name = 'risk.abuse'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'risk abuse'

    name = fields.Char(string="Risk abuse")


class CSOConfiguration(models.Model):
    _name = 'cso.configuration'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'risk abuse'

    name = fields.Char(string="CSO Name")
    region = fields.Many2one(comodel_name='configuration.region', string="Region")

