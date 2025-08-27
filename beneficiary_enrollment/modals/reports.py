import base64
from datetime import timedelta
from io import BytesIO

import xlsxwriter

from odoo import fields, models, api
from odoo.tools.safe_eval import datetime


class KizaziHodarListWizard(models.TransientModel):
    _name = 'kizazi.hodari.report.wizard'

    report_type = fields.Selection([
        ('eligibleforoffer', 'Eligible for offer'),
        ('clhivVariable', 'CLHIV Variable'),
        ('heiVariable', 'HEI Variable'),
        ('profile', 'Profile Export'),
        ('ccwservicesummary', 'CCW Service Summary'),
        ('Duplicatelist', 'Duplicate List'),
        ('caseclosure', 'Case Closure'),
        ('chrsa', 'C/HRSAA'),
        ('graduation', 'Graduation Readiness Assessment')
    ])
    offer_type = fields.Selection([
        ('clhiv', 'CLHIV'),
        ('hei', 'HEI'),
        ('pwlhiv', 'PWLHIV')
    ], string='Offer type')
    region_id = fields.Many2one('configuration.region', string='Region', required=False)
    council_id = fields.Many2one('configuration.council', string='Council', required=False)
    ward_id = fields.Many2one('configuration.ward', string='Ward', required=False)
    date_from = fields.Date(string='Date From', required=False)
    date_to = fields.Date(string='Date To', required=False)

    def excel_serial_date_to_date(serial):
        # Excel incorrectly assumes 1900 was a leap year, so dates after 1900-02-28 need adjustment
        # But for most practical cases, this simple conversion works fine:

        epoch_start = datetime(1899, 12, 30)  # Excel day 1 is 1900-01-01, but offset 2 days for leap bug
        delta = timedelta(days=int(serial))
        return (epoch_start + delta).date()

    @api.depends('report_type')
    def get_report(self):
        file_name = f'Kizazi Hodari report {self.date_from} - {self.date_to} report.xlsx'
        fp = BytesIO()

        workbook = xlsxwriter.Workbook(fp)
        worksheet = workbook.add_worksheet()
        # worksheet.hide_gridlines(2)  # Hide both major and minor gridlines

        # Title format
        title_format = workbook.add_format({
            'bold': True,
            'font_name': 'Arial',
            'font_size': 14,
            'align': 'center',
            'text_wrap': True,
        })
        title_format.set_border()

        # Heading format (not yet used in your sample)
        heading_format = workbook.add_format({
            'font_size': 7,
            'font_name': 'Arial',
            'valign': 'vcenter',
            'text_wrap': True,
        })

        body_format = workbook.add_format({
            'font_size': 8,
            'font_name': 'Arial',
            'valign': 'top',
            'text_wrap': True
        })

        cell_text_format = workbook.add_format({'align': 'left',
                                                'bold': True,
                                                'size': 10,
                                                })
        cell_text_format.set_border()


        cell_text_format_new = workbook.add_format({'align': 'left',
                                                    'size': 9,
                                                    })
        cell_text_format_new.set_border()

        worksheet.set_row(0, 20)
        worksheet.set_column('A:A', 9)
        worksheet.set_column('B:Z', 15)

        # Report-specific content
        if self.report_type == 'eligibleforoffer':
            worksheet.set_row(0, 20)
            worksheet.set_column('A:A', 9)
            worksheet.set_column('B:I', 25)
            # worksheet.set_column('C:C', 15)
            # worksheet.set_column('D:D', 5)
            # worksheet.set_column('E:I', 20)
            # worksheet.set_column('J:K', 8)
            # worksheet.set_column('L:M', 19)
            # worksheet.set_row(1, 20)
            # worksheet.set_row(2, 15)
            # worksheet.set_row(3, 27)
            # worksheet.set_row(4, 28)
            # worksheet.set_row(5, 20)
            # worksheet.set_row(6, 20)
            # worksheet.set_row(7, 20)
            # worksheet.set_row(8, 27)
            if self.offer_type == 'clhiv' or self.offer_type == 'pwlhiv':
                worksheet.merge_range('A1:I1', 'CLHIV/PWLHIV Eligible for offer report', title_format)

                # Step 1: Get excluded CTC IDs from beneficiary.profile
                excluded_ctc_ids = self.env['beneficiary.profile'].search([]).mapped('ctc_id')

                # Step 2: Get eligible dms.txcurr records
                txcurr_rec = self.env['dms.txcurr'].search([
                    ('ctc_id', 'not in', excluded_ctc_ids)
                ])

                # # Step 1: Build domain for filtering txcurr records based on input filters
                # domain = []
                #
                # if self.region_id:
                #     domain += [('region_id', '=', self.region_id.id)]
                #
                # if self.council_id:
                #     domain += [('council_id', '=', self.council_id.id)]
                #
                # if self.ward_id:
                #     domain += [('ward_id', '=', self.ward_id.id)]
                #
                # # if self.date_from and self.date_to:
                # #     domain += [('date_started_art', '>=', self.date_from),
                # #                ('date_started_art', '<=', self.date_to)]
                #
                # # Step 2: Get excluded CTC IDs from beneficiary.profile (based on same filters)
                # excluded_domain = []
                #
                # if self.region_id:
                #     excluded_domain += [('region_id', '=', self.region_id.id)]
                #
                # if self.council_id:
                #     excluded_domain += [('council_id', '=', self.council_id.id)]
                #
                # if self.ward_id:
                #     excluded_domain += [('ward_id', '=', self.ward_id.id)]
                #
                # if self.date_from and self.date_to:
                #     excluded_domain += [('enrollment_date', '>=', self.date_from),
                #                         ('enrollment_date', '<=', self.date_to)]
                #
                # excluded_ctc_ids = self.env['beneficiary.profile'].search(excluded_domain).mapped('ctc_id')
                #
                # # Step 3: Add exclusion logic to txcurr domain
                # if excluded_ctc_ids:
                #     domain += [('ctc_id', 'not in', excluded_ctc_ids)]
                #
                # # Step 4: Search for eligible txcurr records
                # txcurr_rec = self.env['dms.txcurr'].search(domain)

                row = 1

                worksheet.write(row, 0, 'Region', cell_text_format)
                worksheet.write(row, 1, 'Council', cell_text_format)
                worksheet.write(row, 2, 'Facility Name', cell_text_format)
                worksheet.write(row, 3, 'CTC ID', cell_text_format)
                worksheet.write(row, 4, 'DOB', cell_text_format)
                worksheet.write(row, 5, 'Sex', cell_text_format)
                worksheet.write(row, 6, 'Date Of First Test', cell_text_format)
                worksheet.write(row, 7, 'Date of Confirmed Hiv +', cell_text_format)
                worksheet.write(row, 8, 'Next Appointment', cell_text_format)

                row = row + 1
                col = 0

                for all_txcurr_rec in txcurr_rec:
                    ctc_id = all_txcurr_rec.ctc_id
                    dob = all_txcurr_rec.dob
                    sex = all_txcurr_rec.sex
                    date_started_art = all_txcurr_rec.date_started_art
                    date_confirmed_hiv_positive = all_txcurr_rec.date_confirmed_hiv_positive
                    facility_name = all_txcurr_rec.facility_name
                    region = all_txcurr_rec.region
                    council = all_txcurr_rec.council
                    next_appointment_date = all_txcurr_rec.next_appointment_date

                    worksheet.write(row, col, region or '', cell_text_format_new)
                    worksheet.write(row, col + 1, council or '', cell_text_format_new)
                    worksheet.write(row, col + 2, facility_name or '', cell_text_format_new)
                    worksheet.write(row, col + 3, ctc_id or '', cell_text_format_new)
                    worksheet.write(row, col + 4, dob or '', cell_text_format_new)
                    worksheet.write(row, col + 5, sex or '', cell_text_format_new)
                    worksheet.write(row, col + 6, date_started_art   or '', cell_text_format_new)
                    worksheet.write(row, col + 7, date_confirmed_hiv_positive or '', cell_text_format_new)
                    worksheet.write(row, col + 8, next_appointment_date or '', cell_text_format_new)

                    row = row + 1

            elif self.offer_type == 'hei':
                worksheet.merge_range('A1:I1', 'HEI Eligible for offer report', title_format)

                # Step 1: Get excluded HEI IDs from beneficiary.profile
                excluded_hei_ids = self.env['beneficiary.profile'].search([]).mapped('hei_id')

                # Step 2: Get eligible dms.HEI records
                txcurr_rec = self.env['dms.hei'].search([
                    ('hei_id', 'not in', excluded_hei_ids)
                ])

                # # Step 1: Build domain for filtering txcurr records based on input filters
                # domain = []
                #
                # if self.region_id:
                #     domain += [('region_id', '=', self.region_id.id)]
                #
                # if self.council_id:
                #     domain += [('council_id', '=', self.council_id.id)]
                #
                # if self.ward_id:
                #     domain += [('ward_id', '=', self.ward_id.id)]
                #
                # # if self.date_from and self.date_to:
                # #     domain += [('date_started_art', '>=', self.date_from),
                # #                ('date_started_art', '<=', self.date_to)]
                #
                # # Step 2: Get excluded CTC IDs from beneficiary.profile (based on same filters)
                # excluded_domain = []
                #
                # if self.region_id:
                #     excluded_domain += [('region_id', '=', self.region_id.id)]
                #
                # if self.council_id:
                #     excluded_domain += [('council_id', '=', self.council_id.id)]
                #
                # if self.ward_id:
                #     excluded_domain += [('ward_id', '=', self.ward_id.id)]
                #
                # if self.date_from and self.date_to:
                #     excluded_domain += [('enrollment_date', '>=', self.date_from),
                #                         ('enrollment_date', '<=', self.date_to)]
                #
                # excluded_ctc_ids = self.env['beneficiary.profile'].search(excluded_domain).mapped('ctc_id')
                #
                # # Step 3: Add exclusion logic to txcurr domain
                # if excluded_ctc_ids:
                #     domain += [('ctc_id', 'not in', excluded_ctc_ids)]
                #
                # # Step 4: Search for eligible txcurr records
                # txcurr_rec = self.env['dms.txcurr'].search(domain)

                row = 1

                worksheet.write(row, 0, 'Region', cell_text_format)
                worksheet.write(row, 1, 'Council', cell_text_format)
                worksheet.write(row, 2, 'Facility Name', cell_text_format)
                worksheet.write(row, 3, 'HEI ID', cell_text_format)
                worksheet.write(row, 4, 'DOB', cell_text_format)
                worksheet.write(row, 5, 'Sex', cell_text_format)
                worksheet.write(row, 8, 'Mother ID', cell_text_format)
                worksheet.write(row, 9, 'First DBS Test', cell_text_format)
                worksheet.write(row, 10, 'Results', cell_text_format)

                row = row + 1
                col = 0

                for all_txcurr_rec in txcurr_rec:
                    hei_id = all_txcurr_rec.hei_id
                    dob = all_txcurr_rec.dob
                    sex = all_txcurr_rec.sex
                    first_dbs_test = all_txcurr_rec.first_dbs_test_date
                    test_result = all_txcurr_rec.test_result_id
                    facility_name = all_txcurr_rec.facility_name
                    region = all_txcurr_rec.region_id
                    council = all_txcurr_rec.council_id
                    mother_id = all_txcurr_rec.mother_id

                    worksheet.write(row, col, region or '', cell_text_format_new)
                    worksheet.write(row, col + 1, council or '', cell_text_format_new)
                    worksheet.write(row, col + 2, facility_name or '', cell_text_format_new)
                    worksheet.write(row, col + 3, hei_id or '', cell_text_format_new)
                    worksheet.write(row, col + 4, dob or '', cell_text_format_new)
                    worksheet.write(row, col + 5, sex or '', cell_text_format_new)
                    worksheet.write(row, col + 6, mother_id or '', cell_text_format_new)
                    worksheet.write(row, col + 7, first_dbs_test or '', cell_text_format_new)
                    worksheet.write(row, col + 8, test_result or '', cell_text_format_new)

                    row = row + 1

        elif self.report_type == 'profile':
            # worksheet.merge_range('A1:M2', 'CCW SERVICE SUMMARY Report', title_format)
            worksheet.set_row(0, 20)
            worksheet.set_column('A:A', 9)
            worksheet.set_column('B:I', 25)
            worksheet.set_column('J:J', 21)
            worksheet.set_column('K:K', 18)
            worksheet.set_column('L:L', 18)
            worksheet.set_column('M:M', 9)
            worksheet.set_column('N:N', 21)

            worksheet.merge_range('A1:N1', 'Profile Report', title_format)

            domain = []

            if self.region_id:
                domain += [('region_id', '=', self.region_id.id)]

            if self.council_id:
                domain += [('council_id', '=', self.council_id.id)]

            if self.ward_id:
                domain += [('ward_id', '=', self.ward_id.id)]

            if self.date_from and self.date_to:
                domain += [('enrollment_date', '>=', self.date_from),
                           ('enrollment_date', '<=', self.date_to)]

            profile_export = self.env['beneficiary.profile'].search(domain)

            row = 1

            worksheet.write(row, 0, 'Region', cell_text_format)
            worksheet.write(row, 1, 'Council', cell_text_format)
            worksheet.write(row, 2, 'Ward', cell_text_format)
            worksheet.write(row, 3, 'Village', cell_text_format)
            worksheet.write(row, 4, 'Beneficiary ID', cell_text_format)
            worksheet.write(row, 5, 'Age', cell_text_format)
            worksheet.write(row, 6, 'Date of Birth', cell_text_format)
            worksheet.write(row, 7, 'Sex', cell_text_format)
            worksheet.write(row, 8, 'CTC ID', cell_text_format)
            worksheet.write(row, 9, 'HEI ID', cell_text_format)
            worksheet.write(row, 10, 'Caregiver BID', cell_text_format)
            worksheet.write(row, 11, 'Enrollment Date', cell_text_format)
            worksheet.write(row, 12, 'Platform', cell_text_format)
            worksheet.write(row, 13, 'Status', cell_text_format)

            row = row + 1
            col = 0

            for profile in profile_export:
                region = profile.region_id.region
                council = profile.council_id.council
                ward = profile.ward_id.ward
                village = profile.village_id.village
                beneficiary_id = profile.bid
                age = profile.age
                dob = profile.date_birth
                sex = profile.sex
                ctc_id = profile.ctc_id
                hei_id = profile.hei_id
                caregiver_bid = profile.caregiver_bid
                enrollment_date = profile.enrollment_date
                platform = profile.platform
                status = profile.state

                worksheet.write(row, col, region , cell_text_format_new)
                worksheet.write(row, col + 1, council or '', cell_text_format_new)
                worksheet.write(row, col + 2, ward or '', cell_text_format_new)
                worksheet.write(row, col + 3, village or '', cell_text_format_new)
                worksheet.write(row, col + 4, beneficiary_id or '', cell_text_format_new)
                worksheet.write(row, col + 5, age or '', cell_text_format_new)
                worksheet.write(row, col + 6, dob or '', cell_text_format_new)
                worksheet.write(row, col + 7, sex or '', cell_text_format_new)
                worksheet.write(row, col + 8, ctc_id or '', cell_text_format_new)
                worksheet.write(row, col + 9, hei_id or '', cell_text_format_new)
                worksheet.write(row, col + 10, caregiver_bid or '', cell_text_format_new)
                worksheet.write(row, col + 11, enrollment_date or '', cell_text_format_new)
                # worksheet.write(row, col + 11, enrollment_date or '', cell_text_format_new)
                worksheet.write(row, col + 12, platform or '', cell_text_format_new)
                worksheet.write(row, col + 13, status or '', cell_text_format_new)

                row = row + 1



        elif self.report_type == 'ccwservicesummary':
            worksheet.merge_range('A1:M2', 'CCW SERVICE SUMMARY Report', title_format)

        elif self.report_type == 'clhivVariable':
            worksheet.merge_range('A1:Z1', 'CLHIV Variable Report', title_format)


            row = 1

            worksheet.write(row, 0, 'Region', cell_text_format)
            worksheet.write(row, 1, 'Council', cell_text_format)
            worksheet.write(row, 2, 'Clinical IP', cell_text_format)
            worksheet.write(row, 3, 'CTC ID', cell_text_format)
            worksheet.write(row, 4, 'Facility Name', cell_text_format)
            worksheet.write(row, 5, 'HFR code', cell_text_format)
            worksheet.write(row, 6, 'Date of Birth (Day-Month-Year)', cell_text_format)
            worksheet.write(row, 7, 'Age  of Today', cell_text_format)
            worksheet.write(row, 8, 'Sex', cell_text_format)
            worksheet.write(row, 9, 'Weight', cell_text_format)
            worksheet.write(row, 10, 'Height', cell_text_format)
            worksheet.write(row, 11, 'Last Visit date (Day-Month-Year)', cell_text_format)
            worksheet.write(row, 12, 'Date First Positive HIV Test (Day-Month-Year)', cell_text_format)
            worksheet.write(row, 13, 'Date Confirmed HIV Positive (Day-Month-Year)', cell_text_format)
            worksheet.write(row, 14, 'First time on ARVs (Day-Month-Year)', cell_text_format)
            worksheet.write(row, 15, 'Next Appointment (Day-Month-Year)', cell_text_format)
            worksheet.write(row, 16, 'Calculated -Next Appointment (Day-Month-Year)', cell_text_format)
            worksheet.write(row, 17, '6MMD ELIGIBLE(Yes/No)', cell_text_format)
            worksheet.write(row, 18, 'Calculated 6MMD', cell_text_format)
            worksheet.write(row, 19, 'On 6MMD', cell_text_format)
            worksheet.write(row, 20, '3 MMD ELIGIBLE (Yes/NO)', cell_text_format)
            worksheet.write(row, 21, 'Calculated on 3MMD', cell_text_format)
            worksheet.write(row, 22, 'On 3 MMD', cell_text_format)
            worksheet.write(row, 23, 'Number Days Dispensed ART Drugs', cell_text_format)
            worksheet.write(row, 24, 'Calculated Number of Days Despencsed ART drugs', cell_text_format)
            worksheet.write(row, 25, 'ARV Adherence Status (G or P) (code 11)', cell_text_format)
            worksheet.write(row, 26, 'ARV Code (code 10)', cell_text_format)
            worksheet.write(row, 27, 'Client Category on ART (code 17)', cell_text_format)
            worksheet.write(row, 28, 'ART Status (code 8)', cell_text_format)
            worksheet.write(row, 29, 'Eligible For HVL Test (Yes/No)', cell_text_format)
            worksheet.write(row, 30, 'Calculated  Eligible For HVL test (Yes/No)', cell_text_format)
            worksheet.write(row, 31, 'Most Recent HVL Test Date (Day-Month-Year)', cell_text_format)
            worksheet.write(row, 32, 'Most Recent HVL Results Date (Day-Month-Year)', cell_text_format)
            worksheet.write(row, 33, 'Most Recent HVL Results', cell_text_format)
            worksheet.write(row, 34, 'Suppressed (<1000 copies)', cell_text_format)
            worksheet.write(row, 35, 'HVL Result Categories', cell_text_format)
            worksheet.write(row, 36, 'Target Not Detected-TND', cell_text_format)
            worksheet.write(row, 37, 'Low - level Viremia (LLV)', cell_text_format)
            worksheet.write(row, 38, 'High Viremia (HiVL)', cell_text_format)
            worksheet.write(row, 39, 'Follow up Status (code 16)', cell_text_format)
            worksheet.write(row, 40, 'Calculated Followup Status (code 16)', cell_text_format)
            worksheet.write(row, 41, 'Pregnant (yes or no)', cell_text_format)
            worksheet.write(row, 42, 'BreastFeeding (yes or no)', cell_text_format)
            worksheet.write(row, 43, 'TB Screening Status', cell_text_format)
            worksheet.write(row, 44, 'TPT Status (code 18)', cell_text_format)
            worksheet.write(row, 45, 'Return To treatment (RTT) (Yes/No)', cell_text_format)
            worksheet.write(row, 46, 'RTT Referrals (Yes/No)', cell_text_format)
            worksheet.write(row, 47, 'EAC Eligible start (Yes/No)', cell_text_format)
            worksheet.write(row, 48, 'EAC initiation', cell_text_format)
            worksheet.write(row, 49, 'Eligible _CPLT EAC', cell_text_format)
            worksheet.write(row, 50, 'Completed EAC', cell_text_format)
            worksheet.write(row, 51, 'HVL test After complete EAC', cell_text_format)
            worksheet.write(row, 52, 'Suppressed after EAC', cell_text_format)
            worksheet.write(row, 53, 'Interrupted to treatment (IIT)', cell_text_format)

            row = row + 1
            col = 0

            clhiv_data = self.env['dms.txcurr'].search([])


            for clinical_data in clhiv_data:
                region = clinical_data.region
                council = clinical_data.council
                clinical_ip = clinical_data.facility_name
                ctc_id = clinical_data.ctc_id
                facility_name = clinical_data.facility_name
                hfr_code = clinical_data.hfr_code
                date_birth = clinical_data.dob
                today_age = clinical_data.today_age
                sex = clinical_data.sex
                weight = clinical_data.weight
                height = clinical_data.height
                last_date_visit_art = clinical_data.last_visit_date
                date_hiv_test = clinical_data.latest_hvl_test_date
                day_confirmed_hiv_positive = clinical_data.date_confirmed_hiv_positive
                first_date_time_art = clinical_data.date_started_art
                next_appointment_date = clinical_data.next_appointment_date
                computed_next_visit_date = clinical_data.computed_next_visit_date
                six_mmd = clinical_data.six_mmd_eligible
                six_mmd_calculated = clinical_data.six_mmd_eligible
                on_six_mmd = clinical_data.six_mmd_eligible
                three_mmd = clinical_data.three_mmd_eligible
                three_mmd_calculated = clinical_data.three_mmd_eligible
                on_three_mmd = clinical_data.three_mmd_eligible
                number_of_days_art = clinical_data.number_of_days_on_art
                number_of_days_art_calculated = clinical_data.number_of_days_on_art
                arv_adherence_status = clinical_data.arv_adherence_status
                arv_code = clinical_data.arv_code
                client_category_art = clinical_data.client_category_on_art
                art_status = clinical_data.art_status
                eligible_for_hvl_test = clinical_data.eligible_for_hvl_test
                eligible_for_hvl_test_calculate = clinical_data.eligible_for_hvl_test
                date_hvl_sample_taken = clinical_data.latest_hvl_test_date
                latest_date_hvl_results = clinical_data.latest_hvl_results_date
                latest_hvl_results = clinical_data.latest_hvl_results

                followed_up_status_code = clinical_data.follow_up_status
                followed_up_status_code_calculated = clinical_data.follow_up_status
                pregnant = clinical_data.is_pregnant
                breast_feeding = clinical_data.is_breastfeeding
                tb_screening_status = clinical_data.tb_screening_status
                tpt_status = clinical_data.tb_status
                rtt = 'NO'
                rtt_referrals = 'NO'

                eac_initiation =  ''
                Eligible_CPLT_EAC =  ''
                completed_eac =  ''

                # worksheet.write(row, col, region or '' , cell_text_format_new)
                # worksheet.write(row, col + 1, council or '', cell_text_format_new)
                # worksheet.write(row, col + 2, clinical_ip or '', cell_text_format_new)
                # worksheet.write(row, col + 3, ctc_id or '', cell_text_format_new)
                # worksheet.write(row, col + 4, facility_name or '', cell_text_format_new)
                # worksheet.write(row, col + 5, hfr_code or '', cell_text_format_new)
                # worksheet.write(row, col + 6, date_birth or '', cell_text_format_new)
                # worksheet.write(row, col + 7, today_age or '', cell_text_format_new)
                # worksheet.write(row, col + 8, sex or '', cell_text_format_new)
                # worksheet.write(row, col + 9, weight or '', cell_text_format_new)
                # worksheet.write(row, col + 10, height or '', cell_text_format_new)
                # worksheet.write(row, col + 11, last_date_visit_art or '', cell_text_format_new)
                # worksheet.write(row, col + 12, date_hiv_test or '', cell_text_format_new)
                # worksheet.write(row, col + 13, day_confirmed_hiv_positive or '', cell_text_format_new)
                # worksheet.write(row, col + 14, first_date_time_art or '', cell_text_format_new)
                # worksheet.write(row, col + 15, next_appointment_date or '', cell_text_format_new)
                # worksheet.write(row, col + 16, computed_next_visit_date or '', cell_text_format_new)
                # worksheet.write(row, col + 17, six_mmd or '', cell_text_format_new)
                # worksheet.write(row, col + 18, six_mmd_calculated or '', cell_text_format_new)
                # worksheet.write(row, col + 19, on_six_mmd or '', cell_text_format_new)
                # worksheet.write(row, col + 20, three_mmd or '', cell_text_format_new)
                # worksheet.write(row, col + 21, three_mmd_calculated or '', cell_text_format_new)
                # worksheet.write(row, col + 22, on_three_mmd or '', cell_text_format_new)
                # worksheet.write(row, col + 23, number_of_days_art or '', cell_text_format_new)
                # worksheet.write(row, col + 24, number_of_days_art_calculated or '', cell_text_format_new)
                # worksheet.write(row, col + 25, arv_adherence_status or '', cell_text_format_new)
                # worksheet.write(row, col + 26, arv_code or '', cell_text_format_new)
                # worksheet.write(row, col + 27, client_category_art or '', cell_text_format_new)
                # worksheet.write(row, col + 28, art_status or '', cell_text_format_new)
                # worksheet.write(row, col + 29, eligible_for_hvl_test or '', cell_text_format_new)
                # worksheet.write(row, col + 30, eligible_for_hvl_test_calculate or '', cell_text_format_new)
                # worksheet.write(row, col + 31, date_hvl_sample_taken or '', cell_text_format_new)
                # worksheet.write(row, col + 32, latest_date_hvl_results or '', cell_text_format_new)
                # worksheet.write(row, col + 33, latest_hvl_results or '', cell_text_format_new)
                # worksheet.write(row, col + 34,  '', cell_text_format_new)
                # worksheet.write(row, col + 35,  '', cell_text_format_new)
                # worksheet.write(row, col + 36,  '', cell_text_format_new)
                # worksheet.write(row, col + 37,  '', cell_text_format_new)
                # worksheet.write(row, col + 38,  '', cell_text_format_new)
                # worksheet.write(row, col + 39, followed_up_status_code, '', cell_text_format_new)
                # worksheet.write(row, col + 40, followed_up_status_code_calculated, '', cell_text_format_new)
                # worksheet.write(row, col + 41, pregnant, '', cell_text_format_new)
                # worksheet.write(row, col + 42, breast_feeding, '', cell_text_format_new)
                # worksheet.write(row, col + 43, tb_screening_status, '', cell_text_format_new)
                # worksheet.write(row, col + 44, tpt_status, '', cell_text_format_new)
                # worksheet.write(row, col + 45, rtt, '', cell_text_format_new)
                # worksheet.write(row, col + 46, rtt_referrals, '', cell_text_format_new)
                # worksheet.write(row, col + 47, '', cell_text_format_new)
                # worksheet.write(row, col + 48, eac_initiation, '', cell_text_format_new)
                # worksheet.write(row, col + 49, Eligible_CPLT_EAC, '', cell_text_format_new)
                # worksheet.write(row, col + 50, completed_eac, '', cell_text_format_new)
                # worksheet.write(row, col + 51, '', cell_text_format_new)
                # worksheet.write(row, col + 52, '', cell_text_format_new)
                # worksheet.write(row, col + 53, '', cell_text_format_new)

                worksheet.write(row, col, region or '', cell_text_format_new)
                worksheet.write(row, col + 1, council or '', cell_text_format_new)
                worksheet.write(row, col + 2, clinical_ip or '', cell_text_format_new)
                worksheet.write(row, col + 3, ctc_id or '', cell_text_format_new)
                worksheet.write(row, col + 4, facility_name or '', cell_text_format_new)
                worksheet.write(row, col + 5, hfr_code or '', cell_text_format_new)
                worksheet.write(row, col + 6, date_birth or '', cell_text_format_new)
                worksheet.write(row, col + 7, today_age or '', cell_text_format_new)
                worksheet.write(row, col + 8, sex or '', cell_text_format_new)
                worksheet.write(row, col + 9, weight or '', cell_text_format_new)
                worksheet.write(row, col + 10, height or '', cell_text_format_new)
                worksheet.write(row, col + 11, last_date_visit_art or '', cell_text_format_new)
                worksheet.write(row, col + 12, date_hiv_test or '', cell_text_format_new)
                worksheet.write(row, col + 13, day_confirmed_hiv_positive or '', cell_text_format_new)
                worksheet.write(row, col + 14, first_date_time_art or '', cell_text_format_new)
                worksheet.write(row, col + 15, next_appointment_date or '', cell_text_format_new)
                worksheet.write(row, col + 16, computed_next_visit_date or '', cell_text_format_new)
                worksheet.write(row, col + 17, six_mmd or '', cell_text_format_new)
                worksheet.write(row, col + 18, six_mmd_calculated or '', cell_text_format_new)
                worksheet.write(row, col + 19, on_six_mmd or '', cell_text_format_new)
                worksheet.write(row, col + 20, three_mmd or '', cell_text_format_new)
                worksheet.write(row, col + 21, three_mmd_calculated or '', cell_text_format_new)
                worksheet.write(row, col + 22, on_three_mmd or '', cell_text_format_new)
                worksheet.write(row, col + 23, number_of_days_art or '', cell_text_format_new)
                worksheet.write(row, col + 24, number_of_days_art_calculated or '', cell_text_format_new)
                worksheet.write(row, col + 25, arv_adherence_status or '', cell_text_format_new)
                worksheet.write(row, col + 26, arv_code or '', cell_text_format_new)
                worksheet.write(row, col + 27, client_category_art or '', cell_text_format_new)
                worksheet.write(row, col + 28, art_status or '', cell_text_format_new)
                worksheet.write(row, col + 29, eligible_for_hvl_test or '', cell_text_format_new)
                worksheet.write(row, col + 30, eligible_for_hvl_test_calculate or '', cell_text_format_new)
                worksheet.write(row, col + 31, date_hvl_sample_taken or '', cell_text_format_new)
                worksheet.write(row, col + 32, latest_date_hvl_results or '', cell_text_format_new)
                worksheet.write(row, col + 33, latest_hvl_results or '', cell_text_format_new)
                worksheet.write(row, col + 34, '', cell_text_format_new)
                worksheet.write(row, col + 35, '', cell_text_format_new)
                worksheet.write(row, col + 36, '', cell_text_format_new)
                worksheet.write(row, col + 37, '', cell_text_format_new)
                worksheet.write(row, col + 38, '', cell_text_format_new)
                worksheet.write(row, col + 39, followed_up_status_code, cell_text_format_new)
                worksheet.write(row, col + 40, followed_up_status_code_calculated, cell_text_format_new)
                worksheet.write(row, col + 41, pregnant, cell_text_format_new)
                worksheet.write(row, col + 42, breast_feeding, cell_text_format_new)
                worksheet.write(row, col + 43, tb_screening_status, cell_text_format_new)
                worksheet.write(row, col + 44, tpt_status, cell_text_format_new)
                worksheet.write(row, col + 45, rtt, cell_text_format_new)
                worksheet.write(row, col + 46, rtt_referrals, cell_text_format_new)
                worksheet.write(row, col + 47, '', cell_text_format_new)
                worksheet.write(row, col + 48, eac_initiation, cell_text_format_new)
                worksheet.write(row, col + 49, Eligible_CPLT_EAC, cell_text_format_new)
                worksheet.write(row, col + 50, completed_eac, cell_text_format_new)
                worksheet.write(row, col + 51, '', cell_text_format_new)
                worksheet.write(row, col + 52, '', cell_text_format_new)
                worksheet.write(row, col + 53, '', cell_text_format_new)

                row = row + 1



        elif self.report_type == 'heiVariable':
            worksheet.merge_range('A1:BF1', 'HEI Variable Report', title_format)

            row = 1

            worksheet.write(row, 0, 'Region', cell_text_format)
            worksheet.write(row, 1, 'Council', cell_text_format)
            worksheet.write(row, 2, 'Clinical IP', cell_text_format)
            worksheet.write(row, 3, 'HEI ID', cell_text_format)
            worksheet.write(row, 4, 'Facility Name', cell_text_format)
            worksheet.write(row, 5, "Facility's HFR code", cell_text_format)
            worksheet.write(row, 6, 'Date of Birth (Day-Month-Year)', cell_text_format)
            worksheet.write(row, 7, 'Age', cell_text_format)
            worksheet.write(row, 8, 'Sex', cell_text_format)
            worksheet.write(row, 9, 'Weight', cell_text_format)
            worksheet.write(row, 10, 'Last Visit date', cell_text_format)
            worksheet.write(row, 11, 'MotherPatientID', cell_text_format)
            worksheet.write(row, 12, 'InfantStatusDate', cell_text_format)
            worksheet.write(row, 13, 'InfantStatusCode', cell_text_format)
            worksheet.write(row, 14, 'First DBS Test Date', cell_text_format)
            worksheet.write(row, 15, 'TestingAgeCategory', cell_text_format)
            worksheet.write(row, 16, 'HIVTestTypeID', cell_text_format)
            worksheet.write(row, 17, 'TestResultID', cell_text_format)
            worksheet.write(row, 18, 'DBS Not Collected', cell_text_format)
            worksheet.write(row, 19, 'DateResultsGiven', cell_text_format)
            worksheet.write(row, 20, 'Follow up Status', cell_text_format)

            worksheet.write(row, 21, 'Eligible for DBS test <2 Month', cell_text_format)
            worksheet.write(row, 22, 'DBS test <2month', cell_text_format)
            worksheet.write(row, 23, 'Date Tested <2 Month', cell_text_format)
            worksheet.write(row, 24, 'Eligible DBS test 2-12 Month', cell_text_format)
            worksheet.write(row, 25, 'DBS test 2-12month', cell_text_format)
            worksheet.write(row, 26, 'Date Tested 2-12 Month', cell_text_format)
            worksheet.write(row, 27, 'DBS test 13-17 month', cell_text_format)
            worksheet.write(row, 28, 'Date Tested 13-17 Month', cell_text_format)
            worksheet.write(row, 29, 'Eligible for PMTCT FO(Yes/No)', cell_text_format)
            worksheet.write(row, 30, 'Last Test Type (PMTCT FO 18-24 month)', cell_text_format)
            worksheet.write(row, 31, 'Last test Result  (PMTCT FO 18-24) Month', cell_text_format)

            worksheet.write(row, 32, 'PMTCT_FO_Code', cell_text_format)
            worksheet.write(row, 33, 'Last FO status', cell_text_format)
            worksheet.write(row, 34, 'Last status date', cell_text_format)

            row = row + 1
            col = 0




        else:
            worksheet.merge_range('A1:M2', 'Kizazi Hodari Report', title_format)

        workbook.close()
        file_download = base64.b64encode(fp.getvalue())
        fp.close()

        self = self.with_context(default_name=file_name, default_file_download=file_download)

        return {
            'name': 'Kizazi Hodari Report Download',
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'kizazi.hodari.report.excel',
            'type': 'ir.actions.act_window',
            'target': 'new',
            'context': self._context,
        }


class KizaziHodariReportExcel(models.TransientModel):
    _name = 'kizazi.hodari.report.excel'
    _description = "Kizazi Hodari Report Excel Table"

    name = fields.Char('File Name', size=256, readonly=True)
    file_download = fields.Binary('Download Report', readonly=True)
