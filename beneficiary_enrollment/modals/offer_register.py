from odoo import models, fields, api
from odoo.exceptions import UserError, ValidationError


class ClhivProfile(models.Model):
    _name = 'offer.register'
    _description = 'Offer Register'

    # def button_offer_accepted(self):
    #     self.write({'state': 'accept'})
    #     return True

    # def button_offer_accepted(self):
    #     for rec in self:
    #         # Check if ctc_id already exists in beneficiary.profile
    #         if rec.ctc_id:
    #             domain = [('ctc_id', '=', rec.ctc_id.id)]
    #             existing_profile = self.env['beneficiary.profile'].search(domain, limit=1)
    #
    #             if existing_profile:
    #                 raise UserError("Beneficiary is already registered.")
    #
    #             # Lookup region and council Many2one by name
    #             region_id = self.env['configuration.region'].search([('region', '=', rec.region)], limit=1).id
    #             council_id = self.env['configuration.council'].search([('council', '=', rec.council)], limit=1).id
    #
    #             # Create new beneficiary enrollment
    #             self.env['beneficiary.enrollment'].create({
    #                 'first_name': 'Eliuka',
    #                 'ctc_id': rec.ctc_id.id,
    #                 'region_id': rec.region_id,
    #                 'council_id': rec.council_id,
    #                 'ward_id': 3,
    #                 'state': 'draft',
    #             })
    #         if rec.hei_id:
    #             domain = [('hei_id', '=', rec.hei_id.id)]
    #             existing_profile = self.env['beneficiary.profile'].search(domain, limit=1)
    #
    #             if existing_profile:
    #                 raise UserError("Beneficiary is already registered.")
    #
    #             # Create new beneficiary enrollment
    #             self.env['beneficiary.enrollment'].create({
    #                 'first_name': 'Eliuka',
    #                 'hei_id': rec.hei_id.id,
    #                 'region_id': rec.region_id,
    #                 'council_id': rec.council_id,
    #                 'ward_id': 3,
    #                 'state': 'draft',
    #             })
    #
    #         # Optionally update current record state
    #         rec.write({'state': 'accept'})
    #
    #     return True

    def button_offer_accepted(self):
        for rec in self:
            # Check for existing profile
            # Check if offer_acceptance is 'yes'
            if rec.offer_acceptance != 'yes':
                raise ValidationError(
                    "You can only mark as Accepted Offer if RoC accept offer.")

            # if rec.ctc_id:
            #     existing = self.env['beneficiary.profile'].search([('ctc_id', '=', rec.ctc_id.id)], limit=1)
            #     if existing:
            #         raise UserError("Beneficiary with this CTC ID is already registered.")
            # elif rec.hei_id:
            #     existing = self.env['beneficiary.profile'].search([('hei_id', '=', rec.hei_id.id)], limit=1)
            #     if existing:
            #         raise UserError("Beneficiary with this HEI ID is already registered.")
            # else:
            #     raise UserError("Please provide either CTC ID or HEI ID.")

            # Ensure CTC or HEI ID is not duplicated
            if rec.ctc_id:
                exists = self.env['beneficiary.enrollment'].search([('ctc_id', '=', rec.ctc_id.id)], limit=1)
                if exists:
                    raise ValidationError(f"The CTC ID '{rec.ctc_id.ctc_id}' already exists in beneficiary profile.")
            if rec.hei_id:
                exists = self.env['beneficiary.enrollment'].search([('hei_id', '=', rec.hei_id.id)], limit=1)
                if exists:
                    raise ValidationError(f"The HEI ID '{rec.hei_id.hei_id}' already exists in beneficiary profile.")

            # Lookup region and council Many2one by name
            # region_id = self.env['configuration.region'].search([('region', '=', rec.region)], limit=1).id
            # council_id = self.env['configuration.council'].search([('council', '=', rec.council)], limit=1).id
            #
            # if not region_id or not council_id:
            #     raise UserError("Region or Council not found in configuration.")

            # Prepare values
            # vals = {
            #     'first_name': rec.caregiver_first_name,
            #     'middle_name': rec.caregiver_middle_name,
            #     'last_name': rec.caregiver_last_name,
            #     'state': 'draft',
            #     # 'clinical_ip_name': rec.clinical_ip_name,
            #     # 'reporting_month_year': rec.reporting_month_year,
            #     'region_id': rec.region_id.id,
            #     'council_id': rec.council_id.id,
            #     'ward_id': rec.ward_id.id,
            # }
            #
            # if rec.ctc_id:
            #     vals['ctc_id'] = rec.ctc_id.id
            #     # vals['facility'] = rec.facility
            # if rec.hei_id:
            #     vals['hei_id'] = rec.hei_id.id
            #     # vals['facility'] = rec.facility
            #
            # self.env['beneficiary.enrollment'].create(vals)
            # rec.write({'state': 'accept'})

            # Prepare enrollment values
            vals = {
                'first_name': rec.caregiver_first_name,
                'middle_name': rec.caregiver_middle_name,
                'last_name': rec.caregiver_last_name,
                'state': 'draft',
                'region_id': rec.region_id.id,
                'council_id': rec.council_id.id,
                'ward_id': rec.ward_id.id,
                'ccw_id': rec.ccw_id.id,
            }

            # Determine caregiver_identifier based on offer_type
            if rec.offer_type in ['clhiv', 'pwlhiv']:
                vals['caregiver_identifier'] = 'ctc'
            elif rec.offer_type == 'hei':
                vals['caregiver_identifier'] = 'rch'

            # Add HEI or CTC ID
            if rec.ctc_id:
                vals['ctc_id'] = rec.ctc_id
            if rec.hei_id:
                vals['hei_id'] = rec.hei_id

            # Prepare child registration line
            child_vals = {
                'first_name': rec.first_name,
                'middle_name': rec.middle_name,
                'last_name': rec.last_name,
                'beneficiary_type': 'hei' if rec.offer_type == 'hei' else 'ctc',
            }

            # Assign child hei_id or ctc_id
            if rec.hei_id and rec.offer_type == 'hei':
                child_vals['hei_id'] = rec.hei_id.hei_id
            if rec.ctc_id and rec.offer_type in ['clhiv', 'pwlhiv']:
                child_vals['ctc_id'] = rec.ctc_id.ctc_id

            # Add children line to parent enrollment
            vals['children_reg_line_ids'] = [(0, 0, child_vals)]

            # Create record
            self.env['beneficiary.enrollment'].create(vals)

            # Mark offer as accepted
            rec.write({'state': 'accept'})

            # Prepare base values
        #     vals = {
        #         'first_name': rec.caregiver_first_name,
        #         'middle_name': rec.caregiver_middle_name,
        #         'last_name': rec.caregiver_last_name,
        #         'state': 'draft',
        #         'region_id': rec.region_id.id,
        #         'council_id': rec.council_id.id,
        #         'ward_id': rec.ward_id.id,
        #     }
        #
        #     # Set CTC ID and HEI ID if available
        #     if rec.ctc_id:
        #         vals['ctc_id'] = rec.ctc_id
        #     if rec.hei_id:
        #         vals['hei_id'] = rec.hei_id
        #
        #     # Determine caregiver_identifier based on offer_type
        #     if rec.offer_type in ['clhiv', 'pwlhiv']:
        #         vals['caregiver_identifier'] = 'ctc'
        #     elif rec.offer_type == 'hei':
        #         vals['caregiver_identifier'] = 'rch'
        #
        #     # Create Beneficiary Enrollment
        #     self.env['beneficiary.enrollment'].create(vals)
        #
        #     # Update current offer state
        #     rec.write({'state': 'accept'})
        #
        return True

    def button_not_offered(self):
        for record in self:
            # Check if offer_receipt is 'no'
            if record.offer_receipt != 'no':
                raise ValidationError(
                    "You can only mark as 'Not Offered' if 'RoC did not receive offer'.")

            # Check if reason_not_offered is provided
            if not record.reason_not_offered:
                raise ValidationError("Please provide the reason why the offer was not given.")

            # If reason is 'others', then other_not_offered_reason must be filled
            if record.reason_not_offered == 'others' and not record.other_not_offered_reason:
                raise ValidationError("Please specify the 'Reason' for not giving the offer.")

            # If all checks pass, update state
            record.write({'state': 'nooffered'})
        return True


    def button_offer_rejected(self):
        for rec in self:
            # Check for existing profile
            # Check if offer_acceptance is 'yes'
            if rec.offer_acceptance != 'no':
                raise ValidationError(
                    "You can only mark as Rejected Offer if RoC declined offer.")

            # Check if reason_not_offered is provided
            if not rec.reason_not_accept:
                raise ValidationError("Please provide the reason why the offer rejected.")

            # If reason is 'others', then other_not_offered_reason must be filled
            if rec.reason_not_accept == 'others' and not rec.other_reason_not_accept:
                raise ValidationError("Please specify the 'Reason' for offer rejection")

            rec.write({'state': 'reject'})
        return True


    def button_offer_cancelled(self):
        self.write({'state': 'cancel'})
        return True

    state = fields.Selection([
        ('draft', 'Draft'),
        ('accept', 'Accepted'),
        ('nooffered', 'Not Offered'),
        ('reject', 'Rejected'),
        ('cancel', 'Canceled'),
    ], string="Status", default='draft', tracking=True)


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
        return {'domain': {'ccw_id': [('ward_id', 'in', wards)]}}



    # Transfer location
    @api.onchange('transfer_region_id')
    def _onchange_transfer_region_id(self):
        regions = []
        for region in self.transfer_region_id:
            regions.append(region.id)
        return {'domain': {'transfer_council_id': [('region_id', 'in', regions)]}}

    @api.onchange('transfer_council_id')
    def _onchange_transfer_council_id(self):
        councils = []
        for council in self.council_id:
            councils.append(council.id)
        return {'domain': {'transfer_ward_id': [('council_id', 'in', councils)]}}


    @api.onchange('transfer_ward_id')
    def _onchange_transfer_ward_id(self):
        wards = []
        for ward in self.transfer_ward_id:
            wards.append(ward.id)
        return {'domain': {'transfer_village_id': [('ward_id', 'in', wards)]}}


    # General info
    offer_type = fields.Selection([
        ('clhiv', 'CLHIV'),
        ('hei', 'HEI'),
        ('pwlhiv', 'PWLHIV')
    ], string="Offer Type")
    # ctc_id = fields.Many2one(comodel_name='dms.txcurr', string="CTC ID")
    ctc_id = fields.Many2one('dms.txcurr', string="CTC ID")
    ctc = fields.Char(string="CTC ID", related='ctc_id.ctc_id')
    first_name = fields.Char(string='First name')
    middle_name = fields.Char(string='Middle name')
    last_name = fields.Char(string='Last name')

    caregiver_first_name = fields.Char(string='Caregiver First name')
    caregiver_middle_name = fields.Char(string='Caregiver Middle name')
    caregiver_last_name = fields.Char(string='Caregiver Last name')
    caregiver_phone = fields.Char(string='Phone')

    hei_id = fields.Many2one(comodel_name='dms.hei.list', string="HEI ID")
    hei = fields.Char(string="HEI ID", related='hei_id.hei_id')
    region = fields.Char(string="Region", compute='_compute_location_fields', store=False)
    council = fields.Char(string="Council", compute='_compute_location_fields', store=False)
    facility = fields.Char(string="Facility", compute='_compute_location_fields', store=False)
    ward = fields.Char(string="Ward")
    clinical_ip_name = fields.Char(string="Clinical IP’s Name", related='ctc_id.facility_name')
    clinical_ip_name_hei = fields.Char(string="Clinical IP’s Name", related='ctc_id.hfr_code')
    reporting_month_year = fields.Char(string="Reporting Month/Year")
    country_location = fields.Selection([
        ('inside', 'Within the country'),
        ('outside', 'Outside the country'),
    ], string="Country Location")
    country_name = fields.Char(string='Country Name')

    offer_receipt = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
    ], string="Has the Health care provider issued the offer?")

    # reason_not_offered = fields.Selection([
    #     ('ontracing', 'On Tracing'),
    #     ('outcatchment', 'Out of catchment'),
    #     ('transfer', 'Transfer Out'),
    #     ('others', 'others (Specify)'),
    # ], string="Reason not offered")

    reason_not_offered = fields.Selection([
        ('transferred_out', 'Transferred Out'),
        ('out_of_catchment', 'Out of catchment area'),
        ('untraceable', 'Untraceable due to Missing Beneficiary Information'),
        ('died', 'Died'),
        ('rejected_offer', 'Rejected Offer'),
        ('vip_clients', 'VIP Clients do not want to be known'),
        ('financial_stable', 'Financial stable household do not want to be offered'),
        ('self_stigma', 'Self stigma fearing people to know HIV status'),
        ('facility_staff', 'Some are facility staff do not want to be known'),
        ('ask_benefits', 'Some ask for tangible benefits to be enrolled'),
        ('others', 'Others (Specify)'),
    ], string="Reason not offered")

    comment = fields.Text(string='Comment')
    other_not_offered_reason = fields.Char(string='Specify reason')

    offer_acceptance = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
    ], string="Do the RoCs accept the enrollment offer?")
    reason_not_accept = fields.Selection([
        ('affraid', 'Afraid of community eyes'),
        ('notcomfortable', 'Not comfortable with CCWs follow-up'),
        ('stablehousehold', 'stable household'),
        ('others', 'others (Specify)'),
    ], string="Reason not offered")
    other_reason_not_accept = fields.Char(string='Specify reason')


    # Focal person
    focal_person_name = fields.Char(string="KH-SZA Focal Person Name")
    focal_person_title = fields.Char(string="Focal Person Title")
    focal_person_contact = fields.Char(string="Focal Person Contact Number")
    ccw_id = fields.Many2one(comodel_name="volunteer.profile", string='CCW')

    # Leaving location
    region_id = fields.Many2one(comodel_name='configuration.region', string="Region")
    council_id = fields.Many2one(comodel_name='configuration.council', string="Council")
    ward_id = fields.Many2one(comodel_name='configuration.ward', string="Ward")
    village_id = fields.Many2one(comodel_name='configuration.village', string="Village")

    # Transfer  location
    transfer_region_id = fields.Many2one(comodel_name='configuration.region', string="Region")
    transfer_council_id = fields.Many2one(comodel_name='configuration.council', string="Council")
    transfer_ward_id = fields.Many2one(comodel_name='configuration.ward', string="Ward")
    transfer_village_id = fields.Many2one(comodel_name='configuration.village', string="Village")




    @api.depends('offer_type', 'ctc_id.region', 'hei_id.region',
                 'ctc_id.council', 'hei_id.council',
                 'ctc_id.facility_name', 'hei_id.facility_name')
    def _compute_location_fields(self):
        for rec in self:
            if rec.offer_type == 'hei':
                rec.region = rec.hei_id.region
                rec.council = rec.hei_id.council
                rec.facility = rec.hei_id.facility_name
            else:
                rec.region = rec.ctc_id.region
                rec.council = rec.ctc_id.council
                rec.facility = rec.ctc_id.facility_name


    @api.constrains('focal_person_contact')
    def _validate_focal_person_contact(self):
        for record in self:
            if record.focal_person_contact:
                mobile = record.focal_person_contact.strip()
                if not (mobile.isdigit() and len(mobile) == 10 and mobile.startswith('0')):
                    raise ValidationError("Mobile number must start with 0, be exactly 10 digits, and contain only digits.")

    @api.constrains('caregiver_phone')
    def _validate_focal_caregiver_phone(self):
        for record in self:
            if record.caregiver_phone:
                mobile = record.caregiver_phone.strip()
                if not (mobile.isdigit() and len(mobile) == 10 and mobile.startswith('0')):
                    raise ValidationError("Mobile number must start with 0, be exactly 10 digits, and contain only digits.")



    # @api.constrains('ctc_id', 'hei_id')
    # def _check_ctc_id_not_used(self):
    #     for record in self:
    #         if record.ctc_id:
    #             # Check in beneficiary.profile
    #             existing_beneficiary = self.env['beneficiary.profile'].search([
    #                 ('ctc_id', '=', record.ctc_id)
    #             ], limit=1)
    #
    #             # Check in offer.register
    #             existing_offer = self.env['offer.register'].search([
    #                 ('ctc_id', '=', record.ctc_id)
    #             ], limit=1)
    #
    #             if existing_beneficiary:
    #                 raise ValidationError("CTC ID is already registered in Beneficiary Profile.")
    #
    #             if existing_offer:
    #                 raise ValidationError("CTC ID is already registered in Offer.")
    #         elif record.hei_id:
    #             # Check in beneficiary.profile
    #             existing_beneficiary = self.env['beneficiary.profile'].search([
    #                 ('hei_id', '=', record.hei_id)
    #             ], limit=1)
    #
    #             # Check in offer.register
    #             existing_offer = self.env['offer.register'].search([
    #                 ('hei_id', '=', record.hei_id)
    #             ], limit=1)
    #
    #             if existing_beneficiary:
    #                 raise ValidationError("HEI ID is already registered in Beneficiary Profile.")
    #
    #             if existing_offer:
    #                 raise ValidationError("HEI ID is already registered in Offer.")
    #     return True


    @api.constrains('ctc_id', 'hei_id')
    def _check_ctc_id_not_used(self):
        for record in self:
            if record.ctc_id:
                # Check in beneficiary.profile
                existing_beneficiary = self.env['beneficiary.profile'].search([
                    ('ctc_id', '=', record.ctc_id.id),
                    ('id', '!=', record.id)  # avoid self-matching
                ], limit=1)

                # Check in offer.register
                existing_offer = self.env['offer.register'].search([
                    ('ctc_id', '=', record.ctc_id.id),
                    ('id', '!=', record.id)
                ], limit=1)

                if existing_beneficiary:
                    raise ValidationError("CTC ID is already registered in Beneficiary Profile.")

                if existing_offer:
                    raise ValidationError("CTC ID is already registered in Offer.")

            if record.hei_id:
                # Check in beneficiary.profile
                existing_beneficiary = self.env['beneficiary.profile'].search([
                    ('hei_id', '=', record.hei_id.id),
                    ('id', '!=', record.id)
                ], limit=1)

                # Check in offer.register
                existing_offer = self.env['offer.register'].search([
                    ('hei_id', '=', record.hei_id.id),
                    ('id', '!=', record.id)
                ], limit=1)

                if existing_beneficiary:
                    raise ValidationError("HEI ID is already registered in Beneficiary Profile.")

                if existing_offer:
                    raise ValidationError("HEI ID is already registered in Offer.")