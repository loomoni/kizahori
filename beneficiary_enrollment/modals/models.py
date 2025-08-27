import base64
import locale
from datetime import date
from email.policy import default
from io import BytesIO

import xlsxwriter
from dateutil.relativedelta import relativedelta
#from pkg_resources import _

from odoo import fields, models, api
from odoo.addons.test_convert.tests.test_env import record
from odoo.exceptions import ValidationError, UserError
from odoo.tools.safe_eval import datetime


class BeneficiaryEnrollment(models.Model):
    _name = 'beneficiary.enrollment'

    _description = 'Beneficiary Enrollment'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = "caregiver_name"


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
    @api.onchange('ward_id')
    def _onchange_ward_id(self):
        wards = []
        for ward in self.ward_id:
            wards.append(ward.id)
        return {'domain': {'village_id': [('ward_id', 'in', wards)]}}


    # @api.constrains('year_of_birth', 'sex', 'vulnerability', 'ctc_id')
    # @api.onchange('ctc_id')
    # def _check_ctc_id(self):
    #     for rec in self:
    #         # Only validate if CTC ID is set
    #         if not rec.ctc_id or not rec.sex or not rec.year_of_birth:
    #             continue
    #
    #         client = self.env['dms.client'].search([
    #             ('ctc_id', '=', rec.ctc_id),
    #             ('sex', '=', rec.sex)
    #         ], limit=1)
    #
    #         if not client:
    #             raise ValidationError("CTC ID or sex is invalid. Please contact the administrator.")
    #
    #         if client.dob and client.dob.year != rec.year_of_birth:
    #             raise ValidationError("Year of birth does not match CTC record.")

    # @api.constrains('year_of_birth', 'sex', 'vulnerability', 'ctc_id')
    # def _on_change_ctc_id(self):
    #     for rec in self:
    #         client = self.env['dms.client'].search([('ctc_id', '=', rec.ctc_id), ('sex', '=', rec.sex)])
    #         if not client:
    #             raise ValidationError("CTC ID or SEX is invalid, please contact administrator.")
    #         else:
    #             for clientrec in client:
    #                 dob = clientrec.dob
    #                 year = dob.year
    #                 print(year)
    #                 if int(year) == int(rec.year_of_birth):
    #                     pass
    #                 else:
    #                     raise ValidationError("Year of birth is invalid.")


    # @api.constrains('year_of_birth', 'ctc_id','sex', 'vulnerability')
    # def _on_change_ctc_id(self):
    #     for rec in self:
    #         print(rec.year_of_birth)
    #         if rec.vulnerability == 'hiv' and not rec.ctc_id:
    #             client = self.env['dms.client'].search([('ctc_id', '=', rec.ctc_id), ('sex', '=', rec.sex)])
    #             if not client:
    #                 raise ValidationError("CTC ID or SEX is invalid, please contact administrator.")
    #             else:
    #                 for clientrec in client:
    #                     dob = clientrec.dob
    #                     year = dob.year
    #                     print(year)
    #                     if int(year) == int(rec.year_of_birth):
    #                         pass
    #                     else:
    #                         raise ValidationError("Year of birth is invalid.")

    @api.onchange('ward_id')
    def _onchange_ward_id(self):
        wards = []
        for ward in self.ward_id:
            wards.append(ward.id)
        return {'domain': {'ccw_id': [('ward_id', 'in', wards)]}}


    @api.onchange('ward_id')
    def _onchange_ward_id(self):
        wards = []
        for ward in self.ward_id:
            wards.append(ward.id)
        return {'domain': {'village_id': [('ward_id', 'in', wards)]}}



    state = fields.Selection([
        ('draft', 'Draft'),
        ('send', 'Send'),
        ('in_progress', 'In Progress'),
        ('enroll', 'Enrolled'),
        ('cancel', 'Cancel'),
    ], string="Status", default='draft', tracking=True)

    # def button_send(self):
    #     self.write({'state': 'send'})
    #     return True


    @api.depends('caregiver_identifier')
    def button_send(self):
        for record in self:
            if not record.caregiver_identifier:
                raise UserError("Please select a caregiver identifier (RCH or CTC).")

            # Initialize a match flag
            matched = False

            # Loop through child lines and assign types
            # for line in record.children_reg_line_ids:
            #     if record.caregiver_identifier == 'rch':
            #         line.beneficiary_type = 'hei'
            #     elif record.caregiver_identifier == 'ctc':
            #         line.beneficiary_type = 'ctc'

            # After assigning, now check if at least one line has correct type
            if record.caregiver_identifier == 'rch':
                matched = any(line.beneficiary_type == 'hei' for line in record.children_reg_line_ids)
                if not matched:
                    raise UserError("For RCH caregiver, at least one child must have beneficiary type 'HEI'.")
            elif record.caregiver_identifier == 'ctc':
                matched = any(line.beneficiary_type == 'ctc' for line in record.children_reg_line_ids)
                if not matched:
                    raise UserError("For CTC caregiver, at least one child must have beneficiary type 'CTC'.")

            # If all checks pass, set the state to send
            record.write({'state': 'send'})
        return True

        # return True

    def button_in_progress(self):
        self.write({'state': 'in_progress'})
        return True

    # def button_enroll(self):
    #     for rec in self:
    #         if not rec.region_id or not rec.council_id:
    #             raise ValueError("Region and Council must be selected before enrolling.")
    #
    #         region_code = (rec.region_id.region or '')[:3].upper()
    #         council_code = (rec.council_id.council or '')[:3].upper()
    #
    #         # Search for all existing non-null beneficiary_id entries
    #         existing_beneficiaries = self.search([
    #             ('beneficiary_id', '!=', False)
    #         ])
    #
    #         # Extract numbers from existing IDs, e.g., RUV/MDB/CG/00023 → 23
    #         max_number = 0
    #         for b in existing_beneficiaries:
    #             try:
    #                 last_part = b.beneficiary_id.split('/')[-1]
    #                 number = int(last_part)
    #                 max_number = max(max_number, number)
    #             except Exception:
    #                 continue
    #
    #         next_number = str(max_number + 1).zfill(5)
    #         rec.beneficiary_id = f"{region_code}/{council_code}/CG/{next_number}"
    #         self.write({'state': 'enroll'})
    #     return True

    # def action_confirm_region(self):
    #     Location = self.env['configuration.location']
    #     for region in self:
    #         for council in region.council_line_ids:
    #             Location.create({
    #                 'region': region.region,
    #                 'employee_id': region.employee_id.id,
    #                 'council': council.council,
    #             })


    def button_enroll(self):
        for rec in self:
            if not rec.region_id or not rec.council_id:
                raise ValueError("Region and Council must be selected before enrolling.")

            region_code = (rec.region_id.region or '')[:3].upper()
            council_code = (rec.council_id.council or '')[:3].upper()

            # Search for all existing non-null beneficiary_id entries
            existing_beneficiaries = self.search([
                ('beneficiary_id', '!=', False)
            ])

            # Extract numbers from existing IDs, e.g., RUV/MDB/CG/00023 → 23
            max_number = 0
            for b in existing_beneficiaries:
                try:
                    last_part = b.beneficiary_id.split('/')[-1]
                    number = int(last_part)
                    max_number = max(max_number, number)
                except Exception:
                    continue

            next_number = str(max_number + 1).zfill(5)
            rec.short_bid = next_number
            rec.beneficiary_id = f"{region_code}/{council_code}/CG/{next_number}"

        beneficiary = self.env['beneficiary.profile']
        for caregiver  in self:
            beneficiary.create({
                'region_id': caregiver.region_id.id,
                'council_id': caregiver.council_id.id,
                'ward_id': caregiver.ward_id.id,
                'village_id': caregiver.village_id.id,
                'bid': caregiver.beneficiary_id,
                'name': caregiver.caregiver_name,
                'short_bid': caregiver.short_bid,
                'date_birth': caregiver.birth_date,
                'sex': caregiver.sex,
                'type': 'Caregiver',
                'ctc_id': caregiver.ctc_id,
                'hei_id': caregiver.hei_id,
                'caregiver_bid': caregiver.beneficiary_id,
                'enrollment_date': caregiver.interview_date,
                'ccw_id': caregiver.ccw_id.name,
            })
            for children in caregiver.children_reg_line_ids:
                beneficiary.create({
                    'region_id': caregiver.region_id.id,
                    'council_id': caregiver.council_id.id,
                    'ward_id': caregiver.ward_id.id,
                    'village_id': caregiver.village_id.id,
                    'bid': children.beneficiary_id,
                    'name': children.child_name,
                    'short_bid': caregiver.short_bid,
                    'date_birth': children.date_birth,
                    'sex': children.sex,
                    'type': 'child',
                    'ctc_id': children.ctc_id,
                    'hei_id': children.hei_id,
                    'caregiver_bid': caregiver.beneficiary_id,
                    'enrollment_date': caregiver.interview_date,
                    'ccw_id': caregiver.ccw_id.first_name,
                    # 'ccw_id': caregiver.ccw_id.volunteer_id,
                })

            for hcaregiver in self:
                # Create the household record
                household = self.env['households.profile'].create({
                    'name': hcaregiver.caregiver_name,
                    'caregiver_id': hcaregiver.beneficiary_id,
                    'household_size': '2',  # You can replace this with a dynamic value
                    'village_id': hcaregiver.village_id.id,
                    'case_worker': hcaregiver.ccw_id.first_name,
                })

                # Create the children records linked to the household
                for child in hcaregiver.children_reg_line_ids:
                    self.env['households.profile.child'].create({
                        'beneficiary_id': child.beneficiary_id,
                        'name': child.child_name,
                        'sex': child.sex,
                        'date_of_birth': child.date_birth,
                        'household_id': household.id,
                    })
        self.write({'state': 'enroll'})
        return True

    # def button_enroll(self):
    #
    #     Beneficiary = self.env['beneficiary.profile']
    #     Household = self.env['households.profile']
    #     HouseholdChild = self.env['households.profile.child']
    #
    #     for rec in self:
    #         if not rec.region_id or not rec.council_id:
    #             raise ValueError("Region and Council must be selected before enrolling.")
    #
    #         # Generate BID
    #         region_code = (rec.region_id.region or '')[:3].upper()
    #         council_code = (rec.council_id.council or '')[:3].upper()
    #
    #         existing_beneficiaries = self.search([('beneficiary_id', '!=', False)])
    #         max_number = 0
    #         for b in existing_beneficiaries:
    #             try:
    #                 last_part = b.beneficiary_id.split('/')[-1]
    #                 number = int(last_part)
    #                 max_number = max(max_number, number)
    #             except Exception:
    #                 continue
    #
    #         next_number = str(max_number + 1).zfill(5)
    #         rec.short_bid = next_number
    #         rec.beneficiary_id = f"{region_code}/{council_code}/CG/{next_number}"
    #
    #         # Create caregiver profile
    #         caregiver_vals = {
    #             'council_id': rec.council_id.id,
    #             'ward_id': rec.ward_id.id,
    #             'village_id': rec.village_id.id,
    #             'bid': rec.beneficiary_id,
    #             'name': rec.caregiver_name,
    #             'short_bid': rec.short_bid,
    #             'date_birth': rec.birth_date,
    #             'sex': rec.sex,
    #             'type': 'Caregiver',
    #             'ctc_id': rec.ctc_id,
    #             'hei_id': rec.hei_id,
    #             'caregiver_bid': rec.beneficiary_id,
    #             'enrollment_date': rec.interview_date,
    #             # 'ccw_id': rec.ccw_id.volunteer_id.id if rec.ccw_id and rec.ccw_id.volunteer_id else False,
    #         }
    #         caregiver_record = Beneficiary.create(caregiver_vals)
    #
    #         # Create child profiles
    #         for child in rec.children_reg_line_ids:
    #             if not child.beneficiary_id:
    #                 continue  # Skip child if missing BID
    #
    #             child_vals = {
    #                 'council_id': rec.council_id.id,
    #                 'ward_id': rec.ward_id.id,
    #                 'village_id': rec.village_id.id,
    #                 'bid': child.beneficiary_id,
    #                 'name': child.child_name,
    #                 'short_bid': rec.short_bid,
    #                 'date_birth': child.date_birth,
    #                 'sex': child.sex,
    #                 'type': 'child',
    #                 'ctc_id': child.ctc_id,
    #                 'hei_id': child.hei_id,
    #                 'caregiver_bid': rec.beneficiary_id,
    #                 'enrollment_date': rec.interview_date,
    #                 # 'ccw_id': rec.ccw_id.volunteer_id.id if rec.ccw_id and rec.ccw_id.volunteer_id else False,
    #             }
    #             Beneficiary.create(child_vals)
    #
    #         # Create household
    #         household_vals = {
    #             'name': rec.caregiver_name,
    #             'caregiver_id': rec.beneficiary_id,
    #             'household_size': len(rec.children_reg_line_ids) + 1,  # caregiver + children
    #             'village_id': rec.village_id.id,
    #             # 'case_worker': rec.ccw_id.volunteer_id.id if rec.ccw_id and rec.ccw_id.volunteer_id else False,
    #         }
    #         household = Household.create(household_vals)
    #
    #         # Link children to household
    #         for child in rec.children_reg_line_ids:
    #             if not child.beneficiary_id:
    #                 continue
    #             HouseholdChild.create({
    #                 'beneficiary_id': child.beneficiary_id,
    #                 'name': child.child_name,
    #                 'sex': child.sex,
    #                 'date_of_birth': child.date_birth,
    #                 'household_id': household.id,
    #             })
    #
    #     self.write({'state': 'enroll'})
    #     return True
    #
    #     # self.ensure_one()
    #     # child = self.env['children.registration.details'].search([('child_details_id', '=', self.id)], limit=1)
    #     #
    #     # vals = {
    #     #     'enrollment_id': self.id,
    #     #     'council': self.council_id.id,
    #     #     # 'caregiver_name': self.caregiver_name,
    #     #     # 'caregiver_phone': self.mobile,
    #     #     # 'caregiver_age': self.caregiver_age,
    #     #     # 'caregiver_relationship': self.sex,
    #     #     # 'caregiver_location': self.zone_id,
    #     #     # 'region_id': self.region_id.id,
    #     #     # 'district_id': self.district_id.id,
    #     #     # 'ward_id': self.ward_id.id,
    #     # }
    #     #
    #     # if child:
    #     #     child_vals = {
    #     #         field.name: child[field.name]
    #     #         for field in self.env['children.registration.details']._fields.values()
    #     #         if
    #     #         field.name not in ['id', 'create_uid', 'create_date', 'write_uid', 'write_date', 'step', 'step_history',
    #     #                            'child_details_id']
    #     #     }
    #     #     vals.update(child_vals)
    #     #
    #     # self.env['beneficiary.profile'].create(vals)

    def button_reject(self):
        self.write({'state': 'cancel'})
        return True

    @api.onchange('ward_id')
    def _onchange_ward_id(self):
        wards = []
        for ward in self.ward_id:
            wards.append(ward.id)
        return {'domain': {'ccw_id': [('ward_id', 'in', wards)]}}


    # @api.onchange('caregiver_identifier')
    # def _onchange_caregiver_identifier(self):
    #     for record in self:
    #         for line in record.children_reg_line_ids:
    #             if record.caregiver_identifier == 'rch':
    #                 line.beneficiary_type = 'hei'
    #             elif record.caregiver_identifier == 'ctc':
    #                 line.beneficiary_type = 'ctc'
    #

    # Household Screening
    region_id = fields.Many2one(comodel_name='configuration.region', string='Region', required=True)
    council_id = fields.Many2one(comodel_name='configuration.council', string='Council', required=True)
    ward_id = fields.Many2one(comodel_name='configuration.ward', string='Ward', required=True)
    village_id = fields.Many2one(comodel_name='configuration.village', string='Village / Street')
    ccw_id = fields.Many2one(comodel_name="volunteer.profile", string='Case Worker')
    beneficiary_id = fields.Char(string='Beneficiary ID')
    interview_date = fields.Date(string='Date of Interview')
    caregiver_identifier = fields.Selection([('rch', 'Reproductive and Child Health (RCH) Center'),
                                             ('ctc', 'Care and Treatment Center (CTC)')], string='Select', required=True)
    first_name = fields.Char(string='Caregiver First name', required=True)
    middle_name = fields.Char(string='Middle name')
    last_name = fields.Char(string='Last name')
    short_bid = fields.Char(string="Short BID")
    sex = fields.Selection([('Male', 'Male'), ('Female', 'Female')], string='Sex')
    # year_birth = fields.Integer(string='Year of Birth')
    birth_date = fields.Date(string='Date of Birth')
    reason_household_vulnerability = fields.Many2many('house.holding.vulnerability', string='Select All')
    national_id = fields.Char(string='National ID: ')
    referral_number = fields.Char(string='Referral Serial no, if there is referral form')
    mobile = fields.Char(string='Caregiver Mobile')
    consent_enrolled = fields.Selection([('yes', 'Yes'), ('No', 'No')],
                                        string='Do you consent to be enrolled in the project?')
    children_reg_line_ids = fields.One2many(comodel_name="children.registration.details",
                                            inverse_name="child_details_id",
                                            string="Child Details", required=False)
    attachments = fields.Many2many('ir.attachment', string='Attachments')
    caregiver_name = fields.Char(string="Caregiver Name", compute="_compute_caregiver_name", store=True)
    reason_not_enrolled = fields.Selection([
        ('died', 'Died'),
        ('reject_services', 'Reject services'),
        ('transferred_out', 'Transferred Out'),
        ('out_of_catchment', 'Out of catchment area'),
        ('missing_info', 'Missing Beneficiary Information'),
        ('opted_out', 'Opted Out'),
        ('untraceable', 'Untraceable due to Missing Beneficiary Information'),
        ('vip_clients', 'VIP Clients do not want to be known'),
        ('financial_stable', 'Financial stable household do not want to be offered'),
        ('self_stigma', 'Self stigma fearing people to know HIV status'),
        ('facility_staff', 'Some are facility staff do not want to be known'),
        ('ask_benefits', 'Some ask for tangible benefits to be enrolled'),
        ('others', 'Others (Specify)'),
    ], string="Reason not offered")

    @api.depends('first_name', 'middle_name', 'last_name')
    def _compute_caregiver_name(self):
        for record in self:
            names = filter(None, [record.first_name, record.middle_name, record.last_name])
            record.caregiver_name = " ".join(names)

    # Caregiver Registration
    mvc_type = fields.Selection([('Elderly Headed', 'Elderly Headed')], string='Household MVC type')

    # MVC Fields
    step = fields.Selection([
        ('screening', 'House Screening'),
        ('mvc', 'MVC Form'),
        ('fcaa', 'FCAA'),
        ('hrsaa', 'HRSAA'),
        ('gbv', 'GBV Screening'),
        ('child', 'Child Details'),
    ], default='screening', string="Steps")

    # MVC Fields
    year_of_birth = fields.Char(string="Caregiver Year of Birth")
    phone_number = fields.Char(string="Caregiver Phone Number")
    type_mvc_household = fields.Selection([
        ('child', 'Child headed'),
        ('adult', 'Adult headed'),
        ('elder', 'Elderly headed'),
    ], string="Type of MVC Household")
    employment_status = fields.Selection([
        ('employed', 'Employed'),
        ('unemployed', 'Unemployed'),
        ('selfemployeed', 'Self Employed')
    ], string="Employment Status")
    has_insurance = fields.Selection([
        ('No', 'No'),
        ('Yes', 'Yes'),
    ], string="Has Insurance?")
    vulnerability = fields.Selection([
        ('hiv', 'Living with HIV'),
        ('disabled', 'Disabled'),
        ('others', 'Others'),
    ], string="Primary Caregiver Vulnerability", default="disabled")

    ctc_id = fields.Char(string="Caregiver ID")
    hei_id = fields.Char(string="HEI ID")
    children_count = fields.Integer(string="Number of Children in the household")

    # @api.constrains('vulnerability', 'ctc_id')
    # def _check_ctc_id_required(self):
    #     for record in self:
    #         if record.vulnerability == 'hiv':
    #             if record.ctc_id:
    #                 client = self.env['dms.client'].search([
    #                     ('ctc_id', '=', record.ctc_id),
    #                     ('sex', '=', record.sex),
    #                 ], limit=1)
    #
    #                 if not client:
    #                     raise ValidationError("CTC ID or sex is invalid. Please contact the administrator.")
    #             else:
    #                 raise ValidationError("CTC ID is required when the vulnerability is 'Living with HIV'.")
    #         else:
    #             return True

    @api.constrains('vulnerability', 'ctc_id', 'sex', 'year_of_birth')
    def _check_ctc_id_required(self):
        for record in self:
            if record.vulnerability == 'hiv':
                if not record.ctc_id:
                    raise ValidationError("CTC ID is required when the vulnerability is 'Living with HIV'.")

                # Search by CTC ID first
                client_by_ctc = self.env['dms.client'].search([('ctc_id', '=', record.ctc_id)], limit=1)
                if not client_by_ctc:
                    raise ValidationError("The provided CTC ID does not exist in the DMS.")

                # Validate sex
                if client_by_ctc.sex != record.sex:
                    raise ValidationError("The sex provided does not match the DMS record for this CTC ID.")

                # Validate year of birth
                # if int(client_by_ctc.dob.year) != int(record.date_birth.year):
                #     print(int(client_by_ctc.dob.year))
                #     print(int(record.date_birth))
                #     raise ValidationError("The year of birth does not match the DMS record for this CTC ID.")


            # if int(client.dob and client.dob.year) != int(record.year_of_birth):
            #     print(int(client.dob and client.dob.year))
            #     raise ValidationError("Year of birth does not match CTC record.")


    @api.onchange('birth_date')
    def _onchange_birth_date(self):
        if self.birth_date:
            self.year_of_birth = self.birth_date.strftime('%Y')
        else:
            self.year_of_birth = False

    # FCAA Fields
    # FCAA Caregiver Information
    marital_status = fields.Selection([
        ('married', 'Married and living together'),
        ('marriedapart', 'Married and living apart'),
        ('cohabiting', 'Cohabiting (but not married)'),
        ('never', 'Never been married'),
        ('divorced', 'Divorced or separated'),
        ('widow', 'Widow/widower'),
        ('other', 'Other, specify'),
    ], string = "12. Martial Status")
    marital_status_other = fields.Char(string="Marital status Other specify")
    education_level = fields.Selection([
        ('no_schooled', 'No Schooled'),
        ('primary', 'Primary'),
        ('secondary', 'Secondary'),
        ('higher', 'College / Higher')

    ], string = "13. Education Level")

    has_disability = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No')
    ], string="14a. Does caregiver have a disability?")
    disability_type = fields.Selection([
        ('Physical', 'Physical'),
        ('Mental', 'Mental'),
    ], string="14b. What type of disability?")

    saving_groups = fields.Selection([
        ('yes', 'Yes, in Project supported group'),
        ('yesin', 'Yes, In non-project supported group'),
        ('no', 'No, Not in any group'),
    ],string="15a. Saving Group",  help="Are you involved in any formal/informal savings and lending group rotation in your community? (Select & applied)")
    groups_name = fields.Char(string="15b. Group Name")
    lv_name = fields.Char(string="15C. LV Name")
    mobile_money_services = fields.Many2many(comodel_name='mobile.services', string="16. Mobile Money Services", help="Do you use any of the following money services?")
    mobile_money = fields.Selection([
        ('MPESA', 'M-PESA'),
        ('Tigopesa', 'Tigopesa'),
        ('Halopesa', 'Halopesa'),
        ('airtellMoney', 'Airtell Money'),
        ('tpesa', 'T-Pesa'),
        ('Azam', 'Azam Pesa'),
        ('others', 'Others'),
        ('doesnotuse', 'Does not Use'),
    ], string="16. Mobile Money Services")
    have_bank = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No')
    ], string="17a. Bank Account?")

    mobile_bank_services = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No')
    ], string="17b. Mobile banking services?")

    household_shelter = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No')
    ], string="18. Does the household have shelter that is adequate,safe, and dry?")
    dwelling_material = fields.Selection([
        ('mud', 'Mud and/or frass'),
        ('brick', 'Brick'),
        ('concrete', 'Concrete, Cement, aluminium, and/or other material')
    ], string="19. Main material dwelling")
    household_own_land = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No')
    ], string="20. Does the household own land?")
    livestock_owner = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No')
    ], string="Has Livestock?")
    transport_owner = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No')
    ], string="Has Transport?")
    ownership_livestock = fields.Many2many(comodel_name="livestock.type", string="21. Livestock ownership")
    livestock_ownership = fields.Selection([
        ('no_livestock', 'No Livestock'),
        ('chicken', 'Chicken'),
        ('goat', 'Goats'),
        ('cows', 'Cows'),
        ('others', 'Others')
    ], string="21. Livestock ownership")
    ownership_transport = fields.Many2many(comodel_name="transport.type", string="22. Transport ownership")
    home_facilities = fields.Many2many(comodel_name="home.utilities", string="23. Household own any of the below?")
    transport_ownership = fields.Selection([
        ('bicycle', 'Bicycle'),
        ('bajaji', 'Bajaji'),
        ('tractor', 'Tractor'),
        ('motorcycle', 'Motorcycle/Moped'),
        ('car', 'Motor vehicle/Car'),
        ('no_above', 'None of the above')
    ], string="22. Transport ownership")
    children_clothes_condition = fields.Selection([
        ('adequate', 'Adequate condition'),
        ('inadequate', 'Inadequate condition'),
        ('nochild', 'No child around during interview'),
    ], string="24. Condition of children's clothes and shoes")

    income_sources = fields.Many2many('household.income.source', string="25. Main sources of income")

    adults_earned_income = fields.Float(string="26. Number of adults earned income in last 30 days")
    amount_earned_income = fields.Float(string="27. Amount earned during last 30 days")
    amount_saved_income = fields.Float(string="28. Amount saved during last 30 days")

    school_needs_fulfillment = fields.Selection([
        ('always', 'All of the time'),
        ('most', 'Most of the time'),
        ('sometimes', 'Some of the time'),
        ('rarely', 'Rarely'),
        ('never', 'Never'),
    ], string="29. Ability to meet school-related needs in past 6 months")

    medical_needs_fulfillment = fields.Selection([
        ('always', 'All of the time'),
        ('most', 'Most of the time'),
        ('sometimes', 'Some of the time'),
        ('rarely', 'Rarely'),
        ('never', 'Never'),
    ], string="30. Ability to meet medical needs without selling assets")

    no_food_frequency = fields.Selection([
        ('never', 'Never'),
        ('rarely', 'Rarely (once or twice)'),
        ('sometimes', 'Sometimes (3–10 times)'),
        ('often', 'Often (more than 10 times)'),
    ], string="31. Frequency of no food due to lack of resources (past 4 weeks)")

    hungry_sleep_frequency = fields.Selection([
        ('never', 'Never'),
        ('rarely', 'Rarely (once or twice)'),
        ('sometimes', 'Sometimes (3–10 times)'),
        ('often', 'Often (more than 10 times)'),
    ], string="32. Frequency of going to sleep hungry (past 4 weeks)")

    whole_day_no_food_frequency = fields.Selection([
        ('never', 'Never'),
        ('rarely', 'Rarely (once or twice)'),
        ('sometimes', 'Sometimes (3–10 times)'),
        ('often', 'Often (more than 10 times)'),
    ], string="33. Frequency of going whole day without food (past 4 weeks)")

    beating_home = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
    ], string="34. Is beating a child appropriate at home?")

    beating_school = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
    ], string="35. Is beating a child appropriate at school?")

    tika_card_status = fields.Selection([
        ('yeschf', 'Yes, CHF Card'),
        ('all', 'Yes, all children in the HH have a TIKA card'),
        ('some', 'Yes, some children in the HH have a TIKA card'),
        ('none', 'No, none of the children in the HH have a TIKA card'),
    ], string="36. Household has CHF or TIKA cards?")

    # HIV Testing
    hiv_tested = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('refused', 'Refused to continue'),

    ], string="1. Has the CG ever been tested for HIV?")

    hiv_result = fields.Selection([
        ('positive', 'Positive'),
        ('negative', 'Negative'),
        ('unknown', 'Unknown'),
        ('refused', 'Refused'),
    ], string="2. If the CG has been tested, what were the results?")

    # CTC Enrollment & ART
    ctc_enrolled = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
    ], string="Has the caregiver been enrolled into CTC?")

    # ctc_id = fields.Char(string="Caregiver CTC ID")

    ctc_facility_name = fields.Char(string="CTC/Facility name CG is attending", required=False)


    # ART Adherence and Disclosure
    art_adherent = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
    ], string="Has the CG been adherent to ART for past month?")

    attended_ctc = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
    ], string="Has the CG attended all CTC appointments?")

    has_enough_pills = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
    ], string="Does CG have enough pills to next appointment date?")

    attending_support_group = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
    ], string="Is CG attending PLHIV support group?")

    knows_partner_status = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
    ], string="Does CG know HIV status of his/her sexual partner(s)?")

    partner_status = fields.Selection([
        ('positive', 'Positive'),
        ('negative', 'Negative'),
    ], string="If yes, what is the status?")

    # Laboratory Monitoring
    cd4_tested = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
    ], string="Has the CG’s CD4 been tested within last 6 months?")

    vd_tested = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
    ], string="Has the CG’s CD4 been tested within last 12 months?")

    # HIV RISK ASSEMENT
    cough_two_weeks = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('unknown', 'Unknown'),
    ], string="4a. Have you had cough for two or more weeks?")
    fever_two_weeks = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('unknown', 'Unknown'),
    ], string="4b. Have you had fever more than two weeks?")
    night_sweat = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('unknown', 'Unknown'),
    ], string="4.c. Have you had excessive night sweats of any duration ?")
    noticeable_weight = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('unknown', 'Unknown'),
    ], string="4.d. Have you had noticeable weight loss?")
    blood_stained = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('unknown', 'Unknown'),
    ], string="4.e. Have you had blood stained sputum?")
    tuberculosis = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('unknown', 'Unknown'),
    ], string="4.f. Have you ever used Anti tuberculosis drugs?")

    # 5 Sexual Transmitted infection (STI) symptoms assessment
    abnormal_discharged = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('unknown', 'Unknown'),
    ], string="5.a. Have you had abnormal discharged from vagina or penis?")
    burning_urnating = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('unknown', 'Unknown'),
    ], string="5.b. Have you had burning, itching, or pain when urinating (pee)?")
    ulcer_sore = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('unknown', 'Unknown'),
    ], string="5.c. Have you had any ulcer/sore or warts in you genital area?")
    caregiver_sexual = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('unknown', 'Unknown'),
    ], string="6. Does the caregiver have any sexual partners who is HIV infected?")

    # 7. General Health Assessment
    swollen_glands = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('unknown', 'Unknown'),
    ], string="7.a. Have you had swollen glands or lymph nodes?")
    mouth_ulcers = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('unknown', 'Unknown'),
    ], string="7.b. Have you had mouth ulcers, sores, or thrush?")

    recurrent_skin = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('unknown', 'Unknown'),
    ], string="7.c Have you had recurrent skin problems that come and go?")
    caregiver_enrollment_ctc = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('dontknow', "Don't know"),
    ], string="10. Has the caregiver been enrolled into CTC?")
    caregiver_ctc_id = fields.Char(string="CTC ID")
    ctc_facility_name_cg = fields.Char(string="CTC/Facility Name CG is attending")
    art_started = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('dontknow', "don't know"),
    ], string="11. Has the caregiver started ART?")
    cg_adherent_art = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('dontknow', "don't know"),
    ], string="12. Has the CG been adherent to ART for past month?")
    cg_attended_ctc_appointments = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('dontknow', "don't know"),
    ], string="13. Has the CG attended all CTC appointments?")
    cg_have_enough_pills = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('dontknow', "don't know"),
    ], string="14.Does CG have enough pills to next appointment date?")
    cg_attending_plhiv = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('unknown', "Unknown"),
    ], string="15.Is CG attending PLHIV support group?")
    cg_know_hiv_status = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('unknown', "Unknown"),
    ], string="16.Does CG know HIV status of his/her sexual partner(s)?")
    if_cg_know_hiv_status = fields.Selection([
        ('positive', 'Positive'),
        ('negative', 'Negative'),
        ('unknown', "Unknown"),
        ('refused', "Refused"),
    ], string="16.a. If yes, what is the status?")
    has_cg_been_tested_last_six_month = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('unknown', "Unknown"),
    ], string="17.Has the CG's CD4 been tested within last 6months")

    has_cg_been_tested_last_twelve_month = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('unknown', "Unknown"),
    ], string="18.Has the CG's VL been tested within last 12months?")

    # CLHIV question














    # 8.HIV Exposure Assessment
    unprotected_sexual = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('unknown', 'Unknown'),
    ], string="8.a Have you unprotected sexual intercourse?")

    sex_influence = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('unknown', 'Unknown'),
    ], string="8.b Have you had sex while under influence?")
    sex_multiple_partner = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('unknown', 'Unknown'),
    ], string="8.c Have you had multiple partners for the last 12 months?")
    current_abused = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('unknown', 'Unknown'),
    ], string="9.Has the caregiver ever been/currently abused?")
    last_time_cg_hiv_test = fields.Selection([
        ('lesstwelve', 'Less than 12 months'),
        ('moretwelve', 'More than 12 months'),
        ('unknown', 'Unknown'),
    ], string="3. When was the last time the CG had an HIV test?")

    # GBV
    physical_violence = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('norespones', 'No Response')

    ], string="1. Physical violence")

    emotional_violence = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('norespones', 'No Response')
    ], string="2. Emotional violence")

    sexual_violence = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('norespones', 'No Response')
    ], string="3. Sexual violence")

    exploitation_violence = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('norespones', 'No Response')
    ], string="4. Exploitation violence")

    feel_unsafe_at_home = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('norespones', 'No Response')
    ], string="5. Do you/your child feel unsafe while at home?")

    afraid_of_harm = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('norespones', 'No Response')
    ], string="6. Are you/your child afraid someone might cause you/him or her harm?")

    thought_of_self_harm = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('norespones', 'No Response')
    ], string="7. Have you/your child thought of harming yourself/himself or herself?")

    step_history = fields.Char(default='mvc')  # Track visited steps

    @api.constrains('adults_earned_income')
    def _check_adults_earned_income(self):
        for record in self:
            if record.adults_earned_income and record.adults_earned_income > 5:
                raise ValidationError("26. Number of adults earned income in last 30 days 4.")


    @api.constrains('adults_earned_income', 'amount_earned_income')
    def _check_amount_earned_income(self):
        for record in self:
            if record.adults_earned_income and record.adults_earned_income != 0:
                if record.amount_earned_income and record.amount_earned_income == 0:
                    raise ValidationError("27. Amount earned during last 30 days")

    @api.constrains('amount_earned_income', 'amount_saved_income')
    def _check_amounts_not_less_than_minimum(self):
        for record in self:
            if record.amount_earned_income and record.amount_earned_income < 1000:
                raise ValidationError("Amount earned during last 30 days must be at least 1,000.")
            if record.amount_saved_income and record.amount_saved_income < 1000:
                raise ValidationError("Amount saved during last 30 days must be at least 1,000.")


    @api.constrains('mobile')
    def _validate_mobile(self):
        for record in self:
            if record.mobile:
                mobile = record.mobile.strip()
                if not (mobile.isdigit() and len(mobile) == 10 and mobile.startswith('0')):
                    raise ValidationError("Mobile number must start with 0, be exactly 10 digits, and contain only digits.")

    def button_next(self):
        self.write({'step': 'mvc'})
        return True

    def button_back_mvc(self):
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

    def action_show_hrsaa(self):
        self._update_step('hrsaa')

    def action_show_gbv(self):
        self._update_step('gbv')


class CaregiverRegistration(models.Model):
    _name = 'caregiver.registration'
    _description = 'Caregiver Registration'

    # step = fields.Selection([
    #     ('mvc', 'MVC Form'),
    #     ('fcaa', 'FCAA'),
    #     ('hrsaa', 'HRSAA'),
    #     ('gbv', 'GBV Screening'),
    # ], default='mvc')

    step = fields.Selection([
        ('mvc', 'MVC Form'),
        ('fcaa', 'FCAA'),
        ('hrsaa', 'HRSAA'),
        ('gbv', 'GBV'),
        ('child', 'Child Details')
    ], default='mvc')

    step_history = fields.Char(default='mvc')  # Track visited steps

    def _update_step(self, new_step):
        if new_step not in self.step_history.split(','):
            self.step_history += ',' + new_step
        self.write({'step': new_step})

    def action_show_mvc(self):
        self._update_step('mvc')

    def action_show_fcaa(self):
        self._update_step('fcaa')

    def action_show_hrsaa(self):
        self._update_step('hrsaa')

    def action_show_gbv(self):
        self._update_step('gbv')

    # MVC Fields
    first_name = fields.Char()
    middle_name = fields.Char()
    last_name = fields.Char()
    sex = fields.Selection([('M', 'Male'), ('F', 'Female')], string='Sex')
    year_of_birth = fields.Char()
    phone_number = fields.Char()
    type_mvc_household = fields.Selection([
        ('child', 'Child headed'),
        ('adult', 'Adult headed'),
        ('elder', 'Elderly headed'),

    ], string="Type Mvc Household")
    employment_status = fields.Selection([
        ('employed', 'Employed'),
        ('unemployed', 'Unemployed'),
        ('selfemployeed', 'Self Employed')
    ], string="Employment Status")
    has_insurance = fields.Selection([
        ('No', 'No'),
        ('Yes', 'Yes'),
    ], string="Has Insurance?")

    vulnerability = fields.Selection([
        ('hiv', 'Living with HIV'),
        ('disabled', 'Disabled'),
    ], default='disabled')
    ctc_id = fields.Char(string="Caregiver CTC ID")
    children_count = fields.Integer()

    # FCAA Fields
    marital_status = fields.Selection([
        ('single', 'Single'),
        ('married', 'Married'),
        ('divorced', 'Divorced')
    ])
    education_level = fields.Selection([
        ('primary', 'Primary'),
        ('secondary', 'Secondary'),
        ('higher', 'Higher')
    ])
    has_disability = fields.Boolean()

    # def action_show_mvc(self):
    #     self.write({'step': 'mvc'})
    #
    # def action_show_fcaa(self):
    #     self.write({'step': 'fcaa'})
    #
    # def action_show_hrsaa(self):
    #     self.write({'step': 'hrsaa'})
    #
    # def action_show_gbv(self):
    #     self.write({'step': 'gbv'})


