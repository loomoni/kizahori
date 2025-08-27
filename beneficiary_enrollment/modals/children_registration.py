from email.policy import default

from odoo import models, fields, _, api
from odoo.exceptions import ValidationError
from odoo.tools.populate import compute


class ChildrenRegistrationDetails(models.Model):
    _name = 'children.registration.details'
    _description = 'Children Registration'
    _rec_name = "child_name"

    beneficiary_id = fields.Char(string='Beneficiary ID', default='MRG/SIZ/OVC/00012')
    first_name = fields.Char(string='First name', required=False)
    middle_name = fields.Char(string='Middle name')
    last_name = fields.Char(string='Last name')
    child_name = fields.Char(string="Caregiver Name", compute="_compute_child_full_name", store=True)
    sex = fields.Selection([('male', 'Male'), ('female', 'Female')], string='Sex')
    date_birth = fields.Date(string='Date of Birth')
    birth_certificate = fields.Char(string='Birth Certificate', compute="birth_certificate_compute")
    mvc_vulnerability = fields.Many2many(comodel_name="mvc.vulnerability", string='MVC Vulnerability')
    beneficiary_type = fields.Selection([('hei', 'HEI'), ('heisibling', 'HEI Sibling'), ('ctc', 'CLHIV'), ('ctcsibling', 'CLHIV Sibling'), ('other', 'Others')], default="other",
                                        string='Type of Beneficiary')
    hei_id = fields.Char(string='HEI ID')
    ctc_id = fields.Char(string="CTC ID")
    child_school = fields.Selection([('no', 'No'), ('yes', 'Yes')], string='Child Attends School')

    level_school = fields.Selection([
        ('primary', 'Primary'),
        ('secondary', 'Secondary'),
        ('vocationTraning', 'Vocational Training'),
        ('college', 'College'),
    ],
        string='Child Attends School')
    standard_form = fields.Selection([
        ('1', '1'),
        ('2', '2'),
        ('3', '3'),
        ('4', '4'),
        ('5', '5'),
        ('6', '6'),
        ('7', '7')
    ], string='Standard / Form')
    primary_caregiver = fields.Selection(
        [
            ('fathermother', 'Father/Mother'),
            ('grandmotherfather', 'Grand/fatherMother'),
            ('auntuncle', 'Aunt/Uncle'),
            ('stepfathermother', 'Stepfather/Mother'),
            ('sisterbrother', 'Sister/Brother'),
            ('InstitutionalCare', 'Institutional care'),
            ('cousin', 'Cousin'),
            ('familyfriend', 'Family friend'),
            ('fosterparent', 'Foster parent'),
            ('adoptiveparent', 'Adoptive  parent'),
            ('others', 'Others'),
        ],
        string='Child primary caregiver')
    case_opened = fields.Selection([('no', 'No'), ('yes', 'Yes')], string='Case Opened')
    child_details_id = fields.Many2one(comodel_name="beneficiary.enrollment", string="Beneficiary ID", required=False)
    risk_abuse = fields.Selection(
        [('yessa', 'Yes, Sexual abuse'), ('yesea', 'Yes, emotion abuse'), ('yespa', 'Yes, physical abuse'),
         ('yese', 'Yes, exploitation'), ('yesn', 'Yes, neglect'), ('no', 'No')], string='Is the Child at risk of Abuse')
    risk_abuse_past_six_mont = fields.Selection(
        [('yessa', 'Yes, Sexual abuse'), ('yesea', 'Yes, emotion abuse'), ('yespa', 'Yes, physical abuse'),
         ('yese', 'Yes, exploitation'), ('yesn', 'Yes, neglect'), ('no', 'No')], string='Child Abuse in past 6 month')
    household_member_over_fifteen = fields.Selection(
        [('yessa', 'Yes, Sexual abuse'), ('yesea', 'Yes, emotion abuse'), ('yespa', 'Yes, physical abuse'),
         ('yese', 'Yes, exploitation'), ('yesn', 'Yes, neglect'), ('no', 'No')], string='Child Abuse in past 6 month')

    # FCAA
    birth_registration_certificate = fields.Selection(
        [('no', 'No'), ('yes', 'Yes')], string='2. Birth Certificate registration?')
    certificate_number = fields.Char(string="2b. Certificate Number")
    enrolled_school = fields.Selection([('yes', 'Yes, Currently enrolled'), ('no', 'Not, Currently enrolled'), ('notschoolage', 'Not in school age')],
                                       string='3a. Enrolled in School', compute="compute_school_enrollment")
    school_name = fields.Char(string="3b. School Name")
    drop_school_reason = fields.Many2one(comodel_name="schooldrop.reason",
                                         string="4. If dropout From School, what are the reasons?")

    grade_standard_form = fields.Selection([
        ('1', '1'),
        ('2', '2'),
        ('3', '3'),
        ('4', '4'),
        ('5', '5'),
        ('6', '6'),
        ('7', '7')
    ], string='5. What grade/form/year/ is she/he now ?')
    grade_standard_form_previous = fields.Selection([
        ('1', '1'),
        ('2', '2'),
        ('3', '3'),
        ('4', '4'),
        ('5', '5'),
        ('6', '6'),
        ('7', '7'),
        ('notenrolled', 'Was not enrolled in any school')
    ], string='6. What grade/form/year/ was s/he during previous school?')
    children_type = fields.Selection(
        [('yes', 'Yes, in a club that meets at school'), ('yesout', 'Yes, in a club that meets outside the school'),
         ('no', 'Not in club'), ("don't", "Don't know")], string='7. Is s/he in any type of children or teen club?')
    grade_level = fields.Many2one(comodel_name="grade.level", string='What Grade?')
    grade_level_old_school = fields.Many2one(comodel_name="grade.level", string='What Grade previous school?')
    child_risk_abuse = fields.Many2many(comodel_name="risk.abuse", string='9a. Is the child at risk abuse?')
    child_experience_abuse = fields.Many2one(comodel_name="risk.abuse",
                                             string='9b. Has the child experienced abuse within the past 6 month?')
    last_two_weeks_health = fields.Selection([('yes', 'Yes'), ('no', 'No')],
                                             string="8. At any time in the last 2 weeks, has the child been too sick to participate in daily activities?",
                                             help="At any time in the last 2 weeks, has the child been too sick to participate in daily activities?At any time in the last 2 weeks, has the child been too sick to participate in daily activities?")

    # HIV Risk Assessment
    # HEI QN
    hiv_exposed = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
    ], default='yes', string="1. Is the child born from/breastfed by HIV+ mother?", readonly=True)

    hei_card_number = fields.Char(string="1.a HEI Card Number", compute="hei_id_compute")

    facility_name = fields.Char(string="1.b RCH/Facility Name")

    tested_for_hiv = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('refused', 'Refused to continues'),
    ], string="2. Has the child ever tested for HIV?")

    last_test_time = fields.Selection([
        ('6weeks', 'Two months (6–8 weeks)'),
        ('9months', 'Nine months'),
        ('18months', '18 months'),
        ('other', 'Other'),
    ], string="3. When was the last time child had an HIV test?")

    test_result = fields.Selection([
        ('positive', 'Positive'),
        ('negative', 'Negative'),
        ('unknown', 'Unknown'),
        ('refused', 'Refused'),
    ], string="4. What were the results?")

    child_adolescent_been_enrolled = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ("dont", "Don't know"),
    ], string="22. Has the child/adolescent been enrolled into care and treatment clinic ?")
    ctc_card_number = fields.Char(string="CTC Card Number", compute="compute_ctc_card_number")
    ctc_facility_name_attending = fields.Char(string="CTC/Facility name child/adolescent is attending")
    has_child_adolescent_start_art = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ("dont", "Don't know"),
    ], string="23. Has the child/adolescent started ART ?")

    enough_pills = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('unknown', 'Unknown'),
    ], string="24. Does the child/adolescent have enough pills to next appointment date?", tracking=True)

    adherent_art = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('unknown', 'Unknown'),
    ], string="25. Has the child/adolescent been adherent to ART for past month?", tracking=True)

    attended_ctc = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('unknown', 'Unknown'),
    ], string="26. Has the child attended all CTC appointments in the last 6 months?", tracking=True)

    attending_support_group = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('unknown', 'Unknown'),
    ], string="28. Is the child/adolescent attending PLHIV support group or age-appropriate clinic?", tracking=True)

    vl_tested_12months = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('unknown', 'Unknown'),
    ], string="18. Has the child/adolescent's VL been tested within last 12 months?", tracking=True)

    still_breastfeeding = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
    ], string="5. Is the child still breastfeeding?")

    born_from_hiv_positive_mother = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No')
    ], string="Is the child born from/breastfed by HIV+ mother?", required=False)

    # hei_card_number = fields.Char(string="HEI Card Number", required=False)
    #
    # rch_facility_name = fields.Char(string="RCH/Facility Name", required=False)
    #
    # tested_for_hiv = fields.Selection([
    #     ('yes', 'Yes'),
    #     ('no', 'No')
    # ], string="Has the child ever tested for HIV?", required=False)
    #
    # last_test_time = fields.Selection([
    #     ('2_months', 'Two months (6-8 weeks)'),
    #     ('6_months', 'Six months'),
    #     ('9_months', 'Nine months'),
    #     ('12_months', 'Twelve months'),
    # ], string="When was the last time child had an HIV test?", required=False)

    hiv_test_result = fields.Selection([
        ('positive', 'Positive'),
        ('negative', 'Negative'),
        ('unknown', 'Unknown')
    ], string="What were the results?", required=False)

    # Add other fields like ART status, linkage, etc., as needed

    # @api.constrains('rch_facility_name')
    # def _check_rch_facility_name(self):
    #     for record in self:
    #         if not record.rch_facility_name:
    #             raise ValidationError("RCH/Facility Name cannot be empty.")

    # HIV RISK ASSESMENT CLHIV
    child_adolescent_test = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('refused', 'Refused to continue'),
    ], string="6. Has the child/adolescent ever tested for HIV?", tracking=True)
    child_adolescent_test_result = fields.Selection([
        ('positive', 'Positive'),
        ('negative', 'Negative'),
        ('unknown', 'Unknown'),
        ('refused', 'Refused'),
    ], string="7. What were the results?", required=False)



    # VAC Screening

    physical_violence = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No')
    ], string="Physical violence", required=False)

    emotional_violence = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No')
    ], string="Emotional violence", required=False)

    sexual_violence = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No')
    ], string="Sexual violence", required=False)

    exploitation_violence = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No')
    ], string="Exploitation violence", required=False)

    feels_unsafe_at_home = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No')
    ], string="Do you/your child feel unsafe while at home?", required=False)

    fear_of_harm = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No')
    ], string="Are you/your child afraid someone might cause you/him or her harm?", required=False)

    suicidal_thoughts = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No')
    ], string="Have you/your child thought of harming yourself/himself or herself?", required=False)

    step = fields.Selection([
        ('screening', 'House Screening'),
        ('mvc', 'MVC Form'),
        ('fcaa', 'FCAA'),
        ('hiv', 'HIV Risk Assessment'),
        ('vac', 'VAC Screening'),
        ('hpk', 'HPK'),
        ('child', 'Child Details'),
    ], default='mvc', string="Steps")
    step_history = fields.Char(default='mvc', string='MVC')  # Track visited steps


    q9_chronically_ill_member = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('dont_know', "Don't know")
    ], string="9. Is the child/adolescent living with a chronically ill parent or family member?")

    q10_prescribed_arv = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('dont_know', "Don't know")
    ], string="10. Has the child/adolescent or anyone in the child's household ever been prescribed ARVs?")

    q11_parents_deceased = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('dont_know', "Don't know")
    ], string="11. Are one/more siblings or biological parents of the child/adolescent deceased?")

    q12_parents_hiv_positive = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('dont_know', "Don't know")
    ], string="12. Are one/more siblings or biological parents of the child/adolescent HIV positive?")

    q13_malnourished = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('dont_know', "Don't know")
    ], string="13. Is the child/adolescent malnourished?")

    q14_admitted_hospital = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('dont_know', "Don't know")
    ], string="14. Has the child/adolescent ever been admitted to a hospital before?")

    q15_skin_problems = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('dont_know', "Don't know")
    ], string="15. Does the child/adolescent have recurring skin problems?")

    q16_poor_health_last_3_months = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('dont_know', "Don't know")
    ], string="16. Has the child/adolescent had poor health in the last 3 months?")

    q17_cough_one_month = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('dont_know', "Don't know")
    ], string="17. Has the child/adolescent had a cough for one month or more?")

    q18_abuse = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('dont_know', "Don't know")
    ], string="18. Has the child/adolescent ever been or is currently being abused?")


    # HPK
    q1_heard_aids = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
        ('dont_know', "Don't know"),
        ('refused', "Refused")
    ], string="1. Have you ever heard of HIV or an Illness called AIDS?")
    q2_coughing_sneezing = fields.Selection([
        ('yes', 'Yes'), ('no', 'No'), ('dont_know', "Don't Know")
    ], string="2. Coughing and sneezing do not spread HIV")

    q3_sharing_sharp_objects = fields.Selection([
        ('yes', 'Yes'), ('no', 'No'), ('dont_know', "Don't Know")
    ], string="3. Sharing sharp objects can transmit HIV")

    q4_anal_sex = fields.Selection([
        ('yes', 'Yes'), ('no', 'No'), ('dont_know', "Don't Know")
    ], string="4. Woman can get HIV if she has anal sex with a man")

    q5_sharing_glass = fields.Selection([
        ('yes', 'Yes'), ('no', 'No'), ('dont_know', "Don't Know")
    ], string="5. HIV transmission by sharing a glass of water")

    q6_pregnant_women_babies = fields.Selection([
        ('yes', 'Yes'), ('no', 'No'), ('dont_know', "Don't Know")
    ], string="6. Pregnant women with HIV will have babies with AIDS")

    q7_symptoms_appear_fast = fields.Selection([
        ('yes', 'Yes'), ('no', 'No'), ('dont_know', "Don't Know")
    ], string="7. HIV symptoms appear quickly after infection")

    q8_deep_kissing = fields.Selection([
        ('yes', 'Yes'), ('no', 'No'), ('dont_know', "Don't Know")
    ], string="8. HIV can be transmitted through deep kissing")

    q9_sex_during_period = fields.Selection([
        ('yes', 'Yes'), ('no', 'No'), ('dont_know', "Don't Know")
    ], string="9. Woman cannot get HIV from sex during her period")

    q10_antibiotics_prevent_hiv = fields.Selection([
        ('yes', 'Yes'), ('no', 'No'), ('refused', 'Refused'), ('dont_know', "Don't Know")
    ], string="10. Antibiotics can prevent HIV")

    q11_hot_tub_swimming_pool = fields.Selection([
        ('yes', 'Yes'), ('no', 'No'), ('dont_know', "Don't Know")
    ], string="11. HIV transmission in hot tub or swimming pool")

    q12_multiple_partners_risk = fields.Selection([
        ('yes', 'Yes'), ('no', 'No'), ('dont_know', "Don't Know")
    ], string="12. Multiple partners increase HIV risk")

    q13_early_test_accuracy = fields.Selection([
        ('yes', 'Yes'), ('no', 'No'), ('dont_know', "Don't Know")
    ], string="13. HIV test one week after sex can tell if a person has HIV")

    q14_hiv_vaccine = fields.Selection([
        ('yes', 'Yes'), ('no', 'No'), ('dont_know', "Don't Know")
    ], string="14. There is a vaccine that can stop HIV")

    q15_female_condom = fields.Selection([
        ('yes', 'Yes'), ('no', 'No'), ('dont_know', "Don't Know")
    ], string="15. Female condom reduces HIV risk")

    q16_washing_after_sex = fields.Selection([
        ('yes', 'Yes'), ('no', 'No'), ('dont_know', "Don't Know")
    ], string="16. Washing genitals after sex prevents HIV")

    q17_male_circumcision = fields.Selection([
        ('yes', 'Yes'), ('no', 'No'), ('dont_know', "Don't Know")
    ], string="17. Male circumcision reduces HIV risk")

    q18_arv_reduces_transmission = fields.Selection([
        ('yes', 'Yes'), ('no', 'No'), ('refused', 'Refused'), ('dont_know', "Don't Know")
    ], string="18. ARVs reduce risk of HIV transmission and new infections")

    q19_know_testing_place = fields.Selection([
        ('yes', 'Yes'), ('no', 'No'), ('dont_know', "Don't Know")
    ], string="19. Do you know a place where people can go to get tested for HIV?")

    q20_testing_place_desc = fields.Selection([
        ('described_correctly', 'Described correctly'),
        ('could_not_describe', 'Could not describe correctly'),
        ('dont_know', "Don't Know")
    ], string="20. If yes, describe where")

    q21_know_pmtct_place = fields.Selection([
        ('yes', 'Yes'), ('no', 'No'), ('dont_know', "Don't Know")
    ], string="21. Do you know a place where pregnant women can go for PMTCT services?")

    q22_pmtct_place_desc = fields.Selection([
        ('described_correctly', 'Described correctly'),
        ('could_not_describe', 'Could not describe correctly'),
        ('dont_know', "Don't Know")
    ], string="22. If yes, describe where")

    q23_know_circumcision_place = fields.Selection([
        ('yes', 'Yes'), ('no', 'No'), ('dont_know', "Don't Know")
    ], string="23. Do you know a place where men can go to receive medical circumcision?")

    q24_circumcision_place_desc = fields.Selection([
        ('described_correctly', 'Described correctly'),
        ('could_not_describe', 'Could not describe correctly'),
        ('dont_know', "Don't Know")
    ], string="24. If yes, describe where")

    q25_know_art_services_place = fields.Selection([
        ('yes', 'Yes'), ('no', 'No'), ('dont_know', "Don't Know")
    ], string="25. Do you know a place where people can get ART services if HIV positive or have AIDS?")

    q26_art_services_place_desc = fields.Selection([
        ('described_correctly', 'Described correctly'),
        ('could_not_describe', 'Could not describe correctly'),
        ('dont_know', "Don't Know")
    ], string="26. If yes, describe where")

    q27_know_condom_place = fields.Selection([
        ('yes', 'Yes'), ('no', 'No'), ('dont_know', "Don't Know")
    ], string="27. Do you know a place where people can go to get condoms?")

    q28_condom_place_desc = fields.Selection([
        ('described_correctly', 'Described correctly'),
        ('could_not_describe', 'Could not describe correctly'),
        ('dont_know', "Don't Know")
    ], string="28. If yes, describe where")



    @api.depends('hei_id')
    def hei_id_compute(self):
        for rec in self:
            rec.hei_card_number = rec.hei_id

    @api.depends('certificate_number')
    def birth_certificate_compute(self):
        for rec in self:
            rec.birth_certificate = rec.certificate_number


    @api.depends('ctc_id', 'hei_id', 'beneficiary_type')
    def compute_ctc_card_number(self):
        for rec in self:
            if rec.beneficiary_type == 'hei':
                rec.ctc_card_number = rec.hei_id
            elif rec.beneficiary_type == 'ctc':
                rec.ctc_card_number = rec.ctc_id
            else:
                rec.ctc_card_number = ''

    @api.depends('child_school','enrolled_school','grade_standard_form', 'standard_form')
    def compute_school_enrollment(self):
        for rec in self:
            if rec.child_school == 'yes':
                rec.enrolled_school = 'yes'
                rec.grade_standard_form = rec.standard_form
            elif rec.child_school == 'no':
                rec.enrolled_school = 'no'
            else:
                rec.enrolled_school = 'notschoolage'


    @api.constrains('beneficiary_type', 'hei_id')
    def _check_hei_id_required(self):
        for record in self:
            if record.beneficiary_type == 'hei':
                if record.hei_id:
                    client = self.env['dms.hei.list'].search([
                        ('hei_id', '=', record.hei_id),
                        # ('sex', '=', record.sex)
                    ], limit=1)
                    print(record.hei_id)

                    if not client:
                        raise ValidationError("HEI ID or sex is invalid. Please contact the administrator.")

                else:
                    raise ValidationError("HEI ID is required when the Beneficiary is 'HEI")
            else:
                return True



            # facility_name

    @api.constrains('beneficiary_type', 'ctc_id')
    def _check_ctc_id_required(self):
        for record in self:
            if record.beneficiary_type == 'ctc':
                if record.ctc_id:
                    client = self.env['dms.client'].search([
                        ('ctc_id', '=', record.ctc_id),
                        # ('sex', '=', record.sex)

                    ], limit=1)

                    if not client:
                        raise ValidationError("CTC ID or sex is invalid. Please contact the administrator.")

                else:
                    raise ValidationError("CTC ID is required when the Beneficiary is 'CLHIV")
            else:
                return True

    @api.depends('first_name', 'middle_name', 'last_name')
    def _compute_child_full_name(self):
        for record in self:
            names = filter(None, [record.first_name, record.middle_name, record.last_name])
            record.child_name = " ".join(names)

    def button_next(self):
        self.write({'step': 'mvc'})
        return True

    def button_next_child(self):
        self.write({'step': 'child'})
        return True

    def button_screening(self):
        self.write({'step': 'screening'})
        return True

    def action_show_hpk(self):
        self.write({'step': 'hpk'})
        return True

    def _update_step(self, new_step):
        if new_step not in self.step_history.split(','):
            self.step_history += ',' + new_step
        self.write({'step': new_step})

    def action_show_mvc(self):
        self._update_step('mvc')

    def action_show_fcaa(self):
        self._update_step('fcaa')

    def action_show_hiv(self):
        self._update_step('hiv')

    def action_show_vac(self):
        self._update_step('vac')

    def action_show_hpk(self):
        self._update_step('hpk')

