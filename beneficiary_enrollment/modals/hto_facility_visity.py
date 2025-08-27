from email.policy import default

from odoo import models, fields

class HTOFacilityVisit(models.Model):
    _name = 'hto.facility.visity'
    _description = 'HTO Facility Visit'

    # General info
    region = fields.Many2one(comodel_name='configuration.region', string="Region")
    council = fields.Many2one(comodel_name='configuration.council', string="Council")
    date_visit = fields.Date(string="Date of Visit")
    date_next_visit = fields.Date(string="Date of Next Visit")
    facility_name = fields.Char(string="Facility visited")
    hfr_code = fields.Char(string="HFR Code")
    nip_staff_lines_ids = fields.One2many(comodel_name="nip.staff", inverse_name="hto_id",string="NIP STAFF ID")
    facility_staff_lines_ids = fields.One2many(comodel_name="facility.staff", inverse_name="facility_staff_id",string="FACILITY STAFF ID")
    referral_lines_ids = fields.One2many(comodel_name="referrals.lines", inverse_name="hto_id",string="Referral ID")
    art_lines_ids = fields.One2many(comodel_name="art.lines", inverse_name="hto_id",string="Referral ID")
    hvl_sample_lines_ids = fields.One2many(comodel_name="hvl.sample.lines", inverse_name="hvl_sample_line_id",string="hvl ID")
    aec_lines_ids = fields.One2many(comodel_name="eac.initiation.referrals.lines", inverse_name="hvl_sample_line_id", string="AEC ID")
    tbp_lines_ids = fields.One2many(comodel_name="tb.prevention.therapy.lines", inverse_name="tbp_line_id", string="TBP ID")
    dbs_lines_ids = fields.One2many(comodel_name="dbs.test.lines", inverse_name="dbs_line_id", string="DBS ID")
    pmtct_lines_ids = fields.One2many(comodel_name="pmtct.fo.lines", inverse_name="pmtct_line_id", string="DBS ID")

class NipStaff(models.Model):
    _name = 'nip.staff'
    _description = 'NIP Staff'

    name = fields.Char(string="Name")
    position = fields.Char(string="Position / Title")
    hto_id = fields.Many2one('hto.facility.visity', string="Profile")



class FacilityStaff(models.Model):
    _name = 'facility.staff'
    _description = 'Facility Staff'

    name = fields.Char(string="Name")
    position = fields.Char(string="Position / Title")
    facility_staff_id = fields.Many2one('hto.facility.visity', string="Profile")


class ReferralsLines(models.Model):
    _name = 'referrals.lines'
    _description = 'Configuration Referrals '

    name = fields.Many2one(comodel_name="configuration.referrals", string="Name", domain=[('referral_type', '=', 'iit_referral')])
    hto_id = fields.Many2one('hto.facility.visity', string="HTO ID")
    referral_beneficiary_lies_ids = fields.One2many(comodel_name="referrals.lines.beneficiary.id",
                                                     inverse_name="referral_line_id", string="Beneficiary ID")


class ReferralsLinesBeneficiary(models.Model):
    _name = 'referrals.lines.beneficiary.id'
    _description = 'Configuration Referrals '

    beneficiary_id = fields.Char(string="Beneficiary ID")
    referral_line_id = fields.Many2one('referrals.lines', string="HTO ID")



class ConfigurationARTLines(models.Model):
    _name = 'art.lines'
    _description = 'ART Lines'

    name = fields.Many2one(comodel_name="configuration.art", string="Name")
    alhiv_number = fields.Integer(string="All <20 C/ALHIV ")
    alhiv_ukhsz_number = fields.Integer(string="<20 C/ALHIV in UKHSZ Project")
    comment = fields.Text(string="Comment")
    hto_id = fields.Many2one('hto.facility.visity', string="HTO ID")
    treatment_beneficiary_lies_ids = fields.One2many(comodel_name="art.treatment.beneficiary.id", inverse_name="art_line_id", string="Beneficiary ID")


class ArtTreatmentBeneficiaryId(models.Model):
    _name = 'art.treatment.beneficiary.id'
    _description = 'ART Lines'

    beneficiary_id = fields.Char(string="Beneficiary ID")
    art_line_id = fields.Many2one('art.lines', string="HTO ID")


class HVLSampleLines(models.Model):
    _name = 'hvl.sample.lines'
    _description = 'HVL Sample Lines'

    name = fields.Many2one(comodel_name="configuration.referrals", string="Name",
                           domain=[('referral_type', '=', 'hvl_sample')])
    hvl_sample_line_id = fields.Many2one(comodel_name='hto.facility.visity', string="HTO ID")
    hvl_sample_beneficiary_lies_ids = fields.One2many(comodel_name="hvl.sample.lines.beneficiary.id",
                                                     inverse_name="hvl_sample_beneficiary_line_id", string="Beneficiary ID")


class HVLSampleLinesBeneficiaryID(models.Model):
    _name = 'hvl.sample.lines.beneficiary.id'
    _description = 'HVL Sample Lines'

    hvl_sample_beneficiary_line_id = fields.Many2one('hvl.sample.lines', string="HTO ID")
    beneficiary_id = fields.Char(string="Beneficiary ID")
    reason = fields.Many2one(
        comodel_name="configuration.referrals.reason",
        string="Reason",
        domain="[('referrals_reason_line_id', '=', parent.name)]"
    )


class EACInitiationReferralsLines(models.Model):
    _name = 'eac.initiation.referrals.lines'
    _description = 'HVL Sample Lines'

    name = fields.Many2one(comodel_name="configuration.referrals", string="Name", domain=[('referral_type', '=', 'eac_initiation')])
    hvl_sample_line_id = fields.Many2one('hto.facility.visity', string="HTO ID")
    hvl_sample_beneficiary_lies_ids = fields.One2many(comodel_name="eac.initiation.referrals.lines.beneficiary.id",
                                                     inverse_name="eac_initiation_beneficiary_line_id", string="Beneficiary ID")


class EACInitiationReferralsBeneficiaryID(models.Model):
    _name = 'eac.initiation.referrals.lines.beneficiary.id'
    _description = 'HVL Sample Lines'

    beneficiary_id = fields.Char(string="Beneficiary ID")
    reason = fields.Many2one(comodel_name="configuration.referrals.reason", string="Reason", domain="[('referrals_reason_line_id', '=', parent.name)]")
    eac_initiation_beneficiary_line_id = fields.Many2one('eac.initiation.referrals.lines', string="HTO ID")



class TBPreventionTherapyLines(models.Model):
    _name = 'tb.prevention.therapy.lines'
    _description = 'TB Prevention Therapy (TPT)'

    name = fields.Many2one(comodel_name="configuration.referrals", string="Name", domain=[('referral_type', '=', 'tpt')])
    tbp_line_id = fields.Many2one('hto.facility.visity', string="HTO ID")
    tbp_beneficiary_lies_ids = fields.One2many(comodel_name="tb.prevention.therapy.lines.beneficiary.id",
                                                     inverse_name="tb_prevention_beneficiary_line_id", string="Beneficiary ID")


class TBPreventionTherapyBeneficiaryID(models.Model):
    _name = 'tb.prevention.therapy.lines.beneficiary.id'
    _description = 'TB Prevention Therapy (TPT) '

    beneficiary_id = fields.Char(string="Beneficiary ID")
    reason = fields.Many2one(comodel_name="configuration.referrals.reason", string="Reason", domain="[('referrals_reason_line_id', '=', parent.name)]")
    tb_prevention_beneficiary_line_id = fields.Many2one('tb.prevention.therapy.lines', string="HTO ID")


class DBSTestLines(models.Model):
    _name = 'dbs.test.lines'
    _description = 'TB Prevention Therapy (TPT)'

    name = fields.Many2one(comodel_name="configuration.referrals", string="Name", domain=[('referral_type', '=', 'dbs')])
    dbs_line_id = fields.Many2one('hto.facility.visity', string="HTO ID")
    dbs_beneficiary_lies_ids = fields.One2many(comodel_name="dbs.test.lines.beneficiary.id",
                                                     inverse_name="dbs_prevention_beneficiary_line_id", string="Beneficiary ID")


class DBSTestBeneficiaryID(models.Model):
    _name = 'dbs.test.lines.beneficiary.id'
    _description = 'TB Prevention Therapy (TPT) '

    beneficiary_id = fields.Char(string="Beneficiary ID")
    reason = fields.Many2one(comodel_name="configuration.referrals.reason", string="Reason", domain="[('referrals_reason_line_id', '=', parent.name)]")
    dbs_prevention_beneficiary_line_id = fields.Many2one('dbs.test.lines', string="HTO ID")

class PMTCTFoLines(models.Model):
    _name = 'pmtct.fo.lines'
    _description = 'TB Prevention Therapy (TPT)'

    name = fields.Many2one(comodel_name="configuration.referrals", string="Name", domain=[('referral_type', '=', 'pmtct')])
    pmtct_line_id = fields.Many2one('hto.facility.visity', string="HTO ID")
    pmtct_beneficiary_lies_ids = fields.One2many(comodel_name="pmtct.fo.lines.beneficiary.id",
                                                     inverse_name="pmtct_beneficiary_line_id", string="Beneficiary ID")


class PMTCTFoBeneficiaryID(models.Model):
    _name = 'pmtct.fo.lines.beneficiary.id'
    _description = 'PMTCT Prevention Therapy (TPT) '

    beneficiary_id = fields.Char(string="Beneficiary ID")
    reason = fields.Many2one(comodel_name="configuration.referrals.reason", string="Reason", domain="[('referrals_reason_line_id', '=', parent.name)]")
    pmtct_beneficiary_line_id = fields.Many2one('pmtct.fo.lines', string="HTO ID")


# Collection data form tool configuration

class ConfigurationReferrals(models.Model):
    _name = 'configuration.referrals'
    _description = 'Configuration Referrals '

    name = fields.Char(string="Name")
    referral_type = fields.Selection([
        ('iit_referral', 'IIT Referrals'),
        ('hvl_sample', 'HVL Sample collection Referrals'),
        ('eac_initiation', 'AEC initiation Referrals'),
        ('tpt', 'TB Prevention Therapy (TPT) '),
        ('dbs', 'DBS Test Referrals'),
        ('pmtct', 'PMTCT FO Referrals'),

    ])
    reason_required = fields.Boolean(string="Reason Required?", default=False)
    referral_reason_lies_ids = fields.One2many(comodel_name="configuration.referrals.reason",
                                                     inverse_name="referrals_reason_line_id", string="Reasons ID")


class ConfigurationReferralsReason(models.Model):
    _name = 'configuration.referrals.reason'
    _description = 'Configuration Referral reason'

    name = fields.Char(string="Name")
    referrals_reason_line_id = fields.Many2one(comodel_name='configuration.referrals', string="Reason ID")










class ConfigurationARTconfiguration(models.Model):
    _name = 'configuration.art'
    _description = 'Configuration ART '

    name = fields.Char(string="Name")
    ctc_required = fields.Boolean(string="CTC Required?", default=False)


class ConfigurationHvlSample(models.Model):
    _name = 'configuration.hvl.sample'
    _description = 'HVL Sample Collection and EAC initiation'

    name = fields.Char(string="Name")
    reason = fields.Boolean(string="Reason", default=False)
    hvl_sample_reason_lies_ids = fields.One2many(comodel_name="configuration.hvl.sample.reason",
                                                     inverse_name="hvl_sample_reason_line_id", string="Reasons ID")


class ConfigurationHvlSampleReason(models.Model):
    _name = 'configuration.hvl.sample.reason'
    _description = 'HVL Sample Collection reason'

    name = fields.Char(string="Name")
    hvl_sample_reason_line_id = fields.Many2one('configuration.hvl.sample', string="Reason ID")



class PMTCTHEI(models.Model):
    _name = 'configuration.pmtct.hei'
    _description = 'PMTCT-HEI'

    name = fields.Char(string="Name")
    ctc_required = fields.Boolean(string="CTC Required?", default=False)


class ConfigurationItem(models.Model):
    _name = 'configuration.item'
    _description = 'PMTCT-HEI'

    name = fields.Char(string="Name")


