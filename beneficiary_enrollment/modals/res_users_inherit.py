from odoo import models, fields, api



class ResInheritUsers(models.Model):
    _inherit = 'res.users'

    zone_id = fields.Many2one(comodel_name='configuration.zone', string="Zone")
    region_id = fields.Many2many(comodel_name='configuration.region', string="Region")
    council_id = fields.Many2many(comodel_name='configuration.council', string="Council")
    ward_id = fields.Many2many(comodel_name='configuration.ward', string="Ward")
    village_id = fields.Many2one(comodel_name='configuration.village', string="Village")
    is_cso = fields.Boolean(string='Is CSO?', default=False)
    cso_id = fields.Many2one('cso.configuration', string='CSO')



#     zone_id = fields.Many2one(
#         comodel_name='configuration.zone',
#         string="Zone"
#     )
#     region_id = fields.Many2many(
#         comodel_name='configuration.region',
#         string="Region"
#     )
#     council_id = fields.Many2many(
#         comodel_name='configuration.council',
#         string="Council"
#     )
#     ward_id = fields.Many2many(
#         comodel_name='configuration.ward',
#         string="Ward"
#     )
#     village_id = fields.Many2many(
#         comodel_name='configuration.village',
#         string="Village"
#     )
#     is_cso = fields.Boolean(string='Is CSO?', default=False)
#     cso_id = fields.Many2one('cso.configuration', string='CSO')


    # @api.onchange('zone_id')
    # def _onchange_zone_id(self):
    #     """When Zone changes → filter Regions"""
    #     self.region_id = [(5, 0, 0)]  # clear regions
    #     self.council_id = [(5, 0, 0)]  # clear councils
    #     self.ward_id = [(5, 0, 0)]     # clear wards
    #     self.village_id = [(5, 0, 0)]  # clear villages
    #
    #     zones = [self.zone_id.id] if self.zone_id else []
    #     return {
    #         'domain': {
    #             'region_id': [('zone_id', 'in', zones)]
    #         }
    #     }
    #
    # @api.depends('region_id')
    # @api.onchange('region_id')
    # def _onchange_region_id(self):
    #     """When Region changes → filter Councils"""
    #     self.council_id = [(5, 0, 0)]  # clear councils
    #     self.ward_id = [(5, 0, 0)]     # clear wards
    #     self.village_id = [(5, 0, 0)]  # clear villages
    #
    #     regions = [region.id for region in self.region_id]
    #     return {
    #         'domain': {
    #             'council_id': [('region_id', 'in', regions)]
    #         }
    #     }
    #
    # @api.onchange('council_id')
    # def _onchange_council_id(self):
    #     """When Council changes → filter Wards"""
    #     self.ward_id = [(5, 0, 0)]     # clear wards
    #     self.village_id = [(5, 0, 0)]  # clear villages
    #
    #     councils = [council.id for council in self.council_id]
    #     return {
    #         'domain': {
    #             'ward_id': [('council_id', 'in', councils)]
    #         }
    #     }
    #
    # @api.onchange('ward_id')
    # def _onchange_ward_id(self):
    #     """When Ward changes → filter Villages"""
    #     self.village_id = [(5, 0, 0)]  # clear villages
    #
    #     wards = [ward.id for ward in self.ward_id]
    #     return {
    #         'domain': {
    #             'village_id': [('ward_id', 'in', wards)]
    #         }
    #     }
