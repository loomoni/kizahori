# models/res_users.py
from odoo import models, fields, api


class ResInheritUsers(models.Model):
    _inherit = 'res.users'


    # @api.onchange('zone_id')
    # def _onchange_zone_id(self):
    #     zones = []
    #     for zone in self.zone_id:
    #         zones.append(zone.id)
    #     return {'domain': {'region_id': [('zone_id', 'in', zones)]}}
    #
    # @api.onchange('region_id')
    # def _onchange_region_id(self):
    #     regions = []
    #     for region in self.region_id:
    #         regions.append(region.id)
    #     return {'domain': {'council_id': [('region_id', 'in', regions)]}}
    #
    # # @api.onchange('council_id')
    # # def _onchange_council_id(self):
    # #     councils = []
    # #     for council in self.council_id:
    # #         councils.append(council.id)
    # #     return {'domain': {'ward_id': [('council_id', 'in', councils)]}}
    # #
    # @api.onchange('ward_id')
    # def _onchange_ward_id(self):
    #     wards = []
    #     for ward in self.ward_id:
    #         wards.append(ward.id)
    #     return {'domain': {'village_id': [('ward_id', 'in', wards)]}}

    #

    @api.onchange('zone_id')
    def _onchange_zone_id(self):
        zones = [zone.id for zone in self.zone_id]
        return {'domain': {'region_id': [('zone_id', 'in', zones)]}}

    # @api.onchange('region_id')
    # def _onchange_region_id(self):
    #     regions = [region.id for region in self.region_id]
    #     return {'domain': {'council_id': [('region_id', 'in', regions)]}}

    @api.onchange('region_id')
    def _onchange_region_id(self):
        regions = [region.id for region in self.region_id]
        return {
            'domain': {
                'council_id': [('region_id', 'in', regions)]
            }
        }

    # @api.onchange('council_id')
    # def _onchange_council_id(self):
    #     councils = [council.id for council in self.council_id]
    #     return {'domain': {'ward_id': [('council_id', 'in', councils)]}}
    #
    # @api.onchange('ward_id')
    # def _onchange_ward_id(self):
    #     wards = [ward.id for ward in self.ward_id]
    #     return {'domain': {'village_id': [('ward_id', 'in', wards)]}}


    zone_id = fields.Many2one(comodel_name='configuration.zone', string="Zone")
    region_id = fields.Many2many(comodel_name='configuration.region', string="Region")
    council_id = fields.Many2many(comodel_name='configuration.council', string="Council")
    ward_id = fields.Many2many(comodel_name='configuration.ward', string="Ward")
    village_id = fields.Many2one(comodel_name='configuration.village', string="Village")
    is_cso = fields.Boolean(string='Is CSO?', default=False)
    cso_id = fields.Many2one('cso.configuration', string='CSO')

