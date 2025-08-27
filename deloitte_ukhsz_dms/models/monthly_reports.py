from odoo import fields, models, api, _
from odoo.exceptions import ValidationError
import requests
import json


class TxCurr(models.Model):
    '''Defining a TxCurr model.'''

    _name = 'dms.txcurr'
    _description = 'TXCURR'
    _rec_name = 'ctc_id'

    is_preg = fields.Boolean(
        string="PWLHIV",
        compute='_check_pregnant',
        store=True,  # Crucial for graph view
    )
    ctc_id = fields.Char(string='CTC ID', required=True)
    dob = fields.Date(string='Date of birth')
    date_diagnosed_hiv = fields.Date(string='Date first tested positive')
    date_confirmed_hiv_positive = fields.Date(string='Date confirmed HIV positive')
    date_started_art = fields.Date(string='Date Started ART')
    sex = fields.Char(string='Sex')
    hfr_code = fields.Char(string='HFR CODE')
    facility_name = fields.Char(string='HFR CODE')
    region = fields.Char('Region')
    council = fields.Char('Council')
    biometric_enrollment_date = fields.Date(string='Biometric enrollment date')
    today_age = fields.Float(string="Today's Age")
    weight = fields.Float(string="Weight")
    height = fields.Float(string="Height")
    last_visit_date = fields.Date(string='Last Visit Date')
    next_appointment_date = fields.Date(string='Next Appointment')
    three_mmd_eligible = fields.Boolean(string='3MDD Eligible?')
    six_mmd_eligible = fields.Boolean(string='6MDD Eligible?')
    number_of_days_on_art = fields.Integer(string="Number of days in ART")
    arv_adherence_status = fields.Char('ARV Adherence Status')
    arv_code = fields.Char('ARV Code')
    client_category_on_art = fields.Char('Client in category')
    art_status = fields.Char('ART Status')
    latest_hvl_test_date = fields.Date(string='Latest HVL test')
    latest_hvl_results_date = fields.Date(string='Latest HVL results date')
    latest_hvl_results = fields.Float(string='Latest HVL results')
    follow_up_status = fields.Char('Follow up status')
    is_pregnant = fields.Boolean(string='Is Pregnant?')
    is_enrolled = fields.Boolean(string='Is Enrolled?')
    is_breastfeeding = fields.Boolean(string='Is Breastfeeding?')
    tb_screening_status = fields.Char('TB Screening status')
    tb_status = fields.Char('TB status')
    verification_status = fields.Char(string='Verification Status')
    financial_year = fields.Char(string='Financial Year')
    financial_year_quoter = fields.Char(string='Financial Quarter')
    reporting_month = fields.Char(string='Reporting Month')
    verification_status_date = fields.Date("Verification date")
    report_id = fields.Many2one('dms.file.upload', 'clinical data')
    region_id = fields.Many2one('configuration.region', 'Region')
    council_id = fields.Many2one('configuration.council', 'Region')
    state = fields.Selection([
        ('draft', 'Draft'),
        ('running', 'Running'),
        ('done', 'Done')], string='Status', index=True, readonly=True,
        copy=False, default='draft',
        track_visibility="onchange")

    def _check_pregnant(self):
        for ben in self:
            if ben.is_pregnant:
                return True
            else:
                return False

    def get_clhiv(self):
        cso_id = self.env.user.id
        councils = self.env['res.users'].search([('id', '=', cso_id)])
        print(councils.council_id.ids)

        ids = self.env['dms.txcurr'].search(
            [('council_id', 'in', councils.council_id.ids), ('ctc_id', '!=', '')]).ids
        return {
            'name': 'CLHIV LIST',
            'type': 'ir.actions.act_window',
            'view_type': 'form',
            'view_mode': 'tree,form',
            'domain': [('id', 'in', ids)],
            'res_model': 'dms.txcurr',
            'target': 'current'
        }


class HEILIST(models.Model):
    '''Defining a TxCurr model.'''

    _name = 'dms.hei.list'
    _description = 'HEI LIST'
    _rec_name = 'hei_id'

    hei_id = fields.Char(string='HEI ID', required=True)
    mother_id = fields.Char(string='Mother CTC ID')
    dob = fields.Date(string='Date of birth')
    sex = fields.Char(string='Sex')
    weight = fields.Float(string="Weight")
    last_visit_date = fields.Date(string='Last Visit Date')
    age = fields.Float(string="Today's Age")
    first_dbs_test_date = fields.Date(string='First DBS Test Date')
    test_result_id = fields.Char(string='Test Results ID')
    infantStatusDate = fields.Date(string='InfantStatusDate')
    infantStatusCode = fields.Char(string='InfantStatusCode')
    testingAgeCategory = fields.Char(string='TestingAgeCategory')
    facility_name = fields.Char(string='Facility')
    hfr_code = fields.Char(string='HFR CODE')
    HIVTestTypeID = fields.Char(string='HIVTestTypeID')
    follow_up_status = fields.Char(string='Follow up Status')
    PMTCT_FO_Code = fields.Char(string='PMTCT_FO_Code')
    last_test_type = fields.Char(string='Last test type')
    last_test_results = fields.Char(string='Last test results')
    last_fo_status = fields.Char(string='Last FO status')
    dbs_not_collected = fields.Char(string='DBS Not Collected')
    dateResultsGiven = fields.Date(string='DateResultsGiven')
    last_status_date = fields.Date(string='Last status date')
    region = fields.Char('Region')
    council = fields.Char('Council')
    financial_year = fields.Char('FY')
    financial_year_quarter = fields.Char('Quarter')
    reporting_month = fields.Char('Month')
    report_id = fields.Many2one('dms.file.upload', 'HEI LIST data')
    is_enrolled = fields.Boolean(string='Is Enrolled?')
    region_id = fields.Many2one('configuration.region', 'Region')
    council_id = fields.Many2one('configuration.council', 'Region')






