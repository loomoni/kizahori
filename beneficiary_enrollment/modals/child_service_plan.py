from pkg_resources import require

from odoo import models, fields

class ChildServicePlan(models.Model):
    _name = 'child.service.plan'
    _description = 'Child Service Plan'

    # --- Basic Information ---

    child_id_number = fields.Many2one(comodel_name="beneficiary.profile", string="Child Identification Number", required=True)
    child_name = fields.Char(string="Child's Name", required=True, related='child_id_number.name')
    date_of_birth = fields.Date(string="Date of Birth", related='child_id_number.date_birth')
    gender = fields.Char(string="Gender", related='child_id_number.sex')
    # gender = fields.Selection([
    #     ('male', 'Male'),
    #     ('female', 'Female'),
    #     ('other', 'Other')
    # ], string="Gender")

    child_signature = fields.Binary(string="Child Signature")

    planner_name = fields.Char(string="Planner Name")
    planner_title = fields.Char(string="Planner Title", default='CCW')
    planner_signature = fields.Binary(string="Planner Signature")

    family_member_name = fields.Char(string="Family Member Involved")
    family_signature = fields.Binary(string="Family Member Signature")

    household_strengths = fields.Text(string="Household Strengths / Capacities")
    household_challenges = fields.Text(string="Household Challenges")
    main_service_goal = fields.Text(string="Main Goal of the Service Plan")

    # --- Service Plan Areas ---
    service_plan_lines = fields.One2many('child.service.plan.line', 'plan_id', string="Service Areas")



class ChildServicePlanLine(models.Model):
    _name = 'child.service.plan.line'
    _description = 'Service Plan Detail Line'

    plan_id = fields.Many2one('child.service.plan', string="Service Plan")

    area = fields.Selection([
        ('health', 'Health and Nutrition'),
        ('shelter', 'Shelter and Care'),
        ('safety', 'Protection and Safety'),
        ('psychosocial', 'Psychosocial and Social Support'),
        ('education', 'Education and Life Skills'),
        ('economic', 'Economic Strengthening and Household'),
        ('other', 'Other')
    ], string="Service Area")

    # Initial Visit
    initial_assessment = fields.Text(string="Initial Visit - Assessment")
    initial_activities = fields.Text(string="Initial Visit - Activities")
    initial_actor = fields.Char(string="Initial Visit - Responsible Party")
    initial_due_date = fields.Date(string="Initial Visit - Completion Date")

    # Quarterly Follow-up 1
    q1_activities = fields.Text(string="Follow-up Q2 - Activities")
    q1_actor = fields.Char(string="Follow-up Q2 - Responsible Party")
    q1_due_date = fields.Date(string="Follow-up Q2 - Completion Date")

    # Quarterly Follow-up 2
    q2_activities = fields.Text(string="Follow-up Q3 - Activities")
    q2_actor = fields.Char(string="Follow-up Q3 - Responsible Party")
    q2_due_date = fields.Date(string="Follow-up Q3 - Completion Date")

    # Quarterly Follow-up 3
    q3_activities = fields.Text(string="Follow-up Q4 - Activities")
    q3_actor = fields.Char(string="Follow-up Q4 - Responsible Party")
    q3_due_date = fields.Date(string="Follow-up Q4 - Completion Date")