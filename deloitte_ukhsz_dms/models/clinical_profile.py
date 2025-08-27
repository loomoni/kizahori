from odoo import fields, models, api, _
from odoo.exceptions import ValidationError
import requests
import json


class ClinicalProfile(models.Model):
    '''Defining a clinical profile model.'''

    _name = 'clinical.profile'
    _description = 'Clinical profile'

    reporting_clinical_profile_id = fields.Many2one('reporting.clinical.profile', 'Upload clinical data')
    Council = fields.Char(string="Council")
    Region = fields.Char(string="Region")
    HFRCode = fields.Char(string="HFRCode")
    Facility = fields.Char(string="Facility")
    reporting_year = fields.Char(string="FY")
    reporting_period = fields.Char(string="Period")
    reporting_week = fields.Char(string="Week")
    PatientID = fields.Char(string="CTC ID")
    DateOfBirth = fields.Date(string="Date of Birth")
    Sex = fields.Char(string="Sex")
    Weight = fields.Integer(string="Weight")
    NowPregnant = fields.Char(string="NowPregnant")
    NowBreastfeeding = fields.Char(string="NowBreastfeeding")
    LastStatus = fields.Char(string="Last Status")
    LastStatusDate = fields.Date(string="Last Status Date")
    DateFirstPositiveHIVTest = fields.Date(string="Date First Positive HIV Test")
    DateConfirmedHIVPositive = fields.Date(string="Date Confirmed HIV Positive")
    DateFirstTimeOnARV = fields.Date(string="Date First of Time On ARV")
    RegimenARVDescription = fields.Char(string="RegimenARVDescription")
    RegimenCode = fields.Char(string="RegimenCode")
    LastVisitDate = fields.Date(string="Last Visit Date")
    NextAppointmentDate = fields.Date(string="Next Appointment Date")
    DaysART = fields.Integer(string="Number of Days On ART drugs")
    HVLEligible = fields.Boolean(string="HVL Eligible?")
    HVLTestDate = fields.Date(string="HVL Test Date")
    HVLLastResults = fields.Integer(string="HVL Results")
    HVLLastResultsDate = fields.Date(string="HVL Last Results Date")
    StartedEAC = fields.Boolean(string="Started EAC")
    Suppressed = fields.Boolean(string="Suppressed")








