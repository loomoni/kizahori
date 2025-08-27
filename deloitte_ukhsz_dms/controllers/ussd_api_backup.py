from odoo import http
from odoo.http import request

#
# class UssdController(http.Controller):
#
#     @http.route(['/'], type='http', auth='public', methods=['GET', 'POST'], csrf=False)
#     def ussd_callback(self, **kwargs):
#         session_id = kwargs.get('sessionId')
#         service_code = kwargs.get('serviceCode')
#         phone_number = kwargs.get('phoneNumber')
#         text = kwargs.get('text', '')
#
#         # Define your PIN
#
#         defined_pin = "1234"
#         response = ""
#
#         # Split user input into steps
#         inputs = text.split("*")
#
#         if text == "":
#             response = "CON Enter your PIN:"
#
#         elif len(inputs) == 1:
#             # Step 1: Entered PIN
#             entered_pin = inputs[0]
#             if entered_pin == defined_pin:
#                 response = "CON Choose a service:\n"
#                 response += "1. Monthly Services\n"
#                 response += "2. Referral\n"
#                 response += "3. HIV Risk Monitoring\n"
#                 response += "4. Change PIN"
#             else:
#                 response = "END Entered PIN is incorrect."
#
#         elif len(inputs) == 2 and inputs[1] == "3":
#             # Step 3: HIV Risk Monitoring
#             response = "CON Enter <18 OVC ID:" + phone_number
#
#         elif len(inputs) == 3:
#             # Step 4: Ask if child was assessed
#             response = "CON Was the child assessed for HIV?\n1. Yes\n2. No"
#
#         elif len(inputs) == 4 and inputs[3] == "1":
#             # Step 5: Status after assessment
#             response = "CON What was the status?\n1. Positive\n2. Negative/Unknown\n3. Refuse"
#
#         elif len(inputs) == 5 and inputs[4] == "2":
#             # Step 6: Has the child been tested?
#             response = "CON Since the last reporting period, has the child been tested?\n1. Yes\n2. No\n3. Unknown\n4. Refused"
#
#         elif len(inputs) == 6 and inputs[5] == "2":
#             # Step 7: Results if tested
#             response = "CON If the child has been tested, what were the results?\n1. Positive\n2. Negative\n3. Unknown\n4. Refused"
#
#         elif len(inputs) == 7 and inputs[6] == "3":
#             # Step 8: Last test time
#             response = "CON When was the last HIV test?\n1. Within 6 months\n2. Over 6 months"
#
#         else:
#             response = "END Thank you for using our service."
#
#
#         return response



# from odoo import http
# from odoo.http import request


# class UssdController(http.Controller):
#
#     @http.route(['/ussd'], type='http', auth='public', methods=['GET', 'POST'], csrf=False)
#     def ussd_callback(self, **kwargs):
#         session_id = kwargs.get('sessionId')
#         service_code = kwargs.get('serviceCode')
#         phone_number = kwargs.get('phoneNumber')
#         text = kwargs.get('text', '')
#
#         response = ""
#         inputs = text.split("*")
#
#         # Fetch volunteer by phone number and get their defined PIN
#         volunteer = request.env['volunteer.profile'].sudo().search([('phone_number', '=', phone_number)], limit=1)
#         defined_pin = volunteer.ussd_pin if volunteer else None
#
#         if text == "":
#             response = "CON Weka PIN Yako:"
#
#         elif len(inputs) == 1:
#             entered_pin = inputs[0]
#             if defined_pin and entered_pin == defined_pin:
#                 response = "CON CCW:\n"
#                 response += "1. Huduma za mwezi\n"
#                 response += "2. Rufaa\n"
#                 response += "3. Ufuatiliaji viashiria VVU\n"
#                 response += "4. Ripoti ukatili jinsia"
#                 response += "5. Badili PIN"
#             else:
#                 response = "END PIN iliyo wekwa siyo sahihi au CCW hajasajiliwa."
#
#         # elif len(inputs) == 2 and inputs[1] == "1":
#         #     response = "CON Ingiza namba ya Mpokea Huduma:"
#
#         elif len(inputs) == 2 and inputs[1] == "1":
#             # Step 2: After choosing Monthly Services, ask for short_bid
#             response = "CON Ingiza namba ya Mpokea Huduma:"
#
#         elif len(inputs) == 3 and inputs[1] == "1":
#             # Step 3: User has entered short_bid, now fetch beneficiary name
#             short_bid = inputs[2]
#
#             beneficiary = request.env['beneficiary.profile'].sudo().search([('short_bid', '=', short_bid)], limit=1)
#
#             if beneficiary:
#                 response = f"CON {beneficiary.name} amepata huduma mwezi huu?\n1. Ndio\n2. Hapana"
#             else:
#                 response = "END Samahani, namba ya Mpokea Huduma haikupatikana."
#
#

from odoo import http
from odoo.http import request


class UssdController(http.Controller):

    @http.route(['/ussd'], type='http', auth='public', methods=['GET', 'POST'], csrf=False)
    def ussd_callback(self, **kwargs):
        session_id = kwargs.get('sessionId')
        service_code = kwargs.get('serviceCode')
        phone_number = kwargs.get('phoneNumber')
        text = kwargs.get('text', '')

        response = ""
        inputs = text.split("*")

        # Fetch volunteer by phone number and get their defined PIN
        volunteer = request.env['volunteer.profile'].sudo().search([('phone_number', '=', phone_number)], limit=1)
        defined_pin = volunteer.ussd_pin if volunteer else None

        if text == "":
            response = "CON Weka PIN Yako:"

        elif len(inputs) == 1:
            entered_pin = inputs[0]
            if defined_pin and entered_pin == defined_pin:
                response = "CON CCW:\n"
                response += "1. Huduma za mwezi\n"
                response += "2. Rufaa\n"
                response += "3. Ufuatiliaji viashiria VVU\n"
                response += "4. Ripoti ukatili jinsia\n"
                response += "5. Badili PIN"
            else:
                response = "END PIN iliyo wekwa siyo sahihi au CCW hajasajiliwa."

        elif len(inputs) == 2 and inputs[1] == "1":
            response = "CON Ingiza namba ya Mpokea Huduma:"

        elif len(inputs) == 3 and inputs[1] == "1":
            short_bid = inputs[2]
            beneficiary = request.env['beneficiary.profile'].sudo().search([('short_bid', '=', short_bid)], limit=1)

            if beneficiary:
                response = f"CON {beneficiary.name} amepata huduma mwezi huu?\n1. Ndio\n2. Hapana"
            else:
                response = "END Samahani, namba ya Mpokea Huduma haikupatikana."

        elif len(inputs) == 4 and inputs[1] == "1":
            short_bid = inputs[2]
            huduma_status = inputs[3]
            beneficiary = request.env['beneficiary.profile'].sudo().search([('short_bid', '=', short_bid)], limit=1)

            if not beneficiary:
                response = "END Samahani, Mpokea Huduma haikupatikana."
            elif huduma_status == "1":
                response = f"CON Huduma ({beneficiary.name})\n"
                response += "1. Malezi\n"
                response += "2. MUAC\n"
                response += "3. Chakula, Lishe\n"
                response += "4. Afya\n"
                response += "5. Uchumi\n"
                response += "6. Rufaa msaada\n"
                response += "7. Makazi, usafi"
            elif huduma_status == "2":
                response = "END Asante kwa taarifa."

        elif len(inputs) == 5 and inputs[1] == "1" and inputs[4] == "1":
            # Malezi submenu
            response = "CON Malezi\n"
            response += "1. Elimu Malezi maendeleo mtoto (CCD)\n"
            response += "2. Elimu makuzi awali\n"
            response += "3. Kaunganishwa vikundi malezi\n"
            response += "4. Amepokea ujumbe mfupi malezi\n"
            response += "5. Amepokea\n"
            response += "*. More"

        elif len(inputs) == 6 and inputs[1] == "1" and inputs[4] == "1":
            # Handle selected sub-service under Malezi
            short_bid = inputs[2]
            huduma_sub_option = inputs[5]

            beneficiary = request.env['beneficiary.profile'].sudo().search([('short_bid', '=', short_bid)], limit=1)

            malezi_map = {
                "1": "Elimu Malezi maendeleo mtoto (CCD)",
                "2": "Elimu makuzi awali",
                "3": "Kaunganishwa vikundi malezi",
                "4": "Amepokea ujumbe mfupi malezi",
                "5": "Amepokea",
            }

            selected_malezi = malezi_map.get(huduma_sub_option)

            if not beneficiary:
                response = "END Samahani, Mpokea Huduma haikupatikana."
            elif selected_malezi:
                # Save to your model — replace `dms.monthly.service` with your actual model
                request.env['dms.reported.services'].sudo().create({
                    'bid': beneficiary.id,
                    'name': beneficiary.name,
                    'service_category': 'Malezi',
                    'service_detail': selected_malezi,
                    'ccw_phone': phone_number,
                    'service_id': session_id,
                })
                response = f"END Huduma '{selected_malezi}' kwa {beneficiary.name} imerekodiwa. Asante!"
            else:
                response = "END Chaguo la huduma si sahihi."

        else:
            response = "END Chaguo si sahihi. Tafadhali jaribu tena."

        return response






















        # elif len(inputs) == 3:
        #     response = "CON Was the child assessed for HIV?\n1. Yes\n2. No"
        #
        # elif len(inputs) == 4 and inputs[3] == "1":
        #     response = "CON What was the status?\n1. Positive\n2. Negative/Unknown\n3. Refuse"
        #
        # elif len(inputs) == 5 and inputs[4] == "2":
        #     response = "CON Since the last reporting period, has the child been tested?\n1. Yes\n2. No\n3. Unknown\n4. Refused"
        #
        # elif len(inputs) == 6 and inputs[5] == "2":
        #     response = "CON If the child has been tested, what were the results?\n1. Positive\n2. Negative\n3. Unknown\n4. Refused"
        #
        # elif len(inputs) == 7 and inputs[6] == "3":
        #     response = "CON When was the last HIV test?\n1. Within 6 months\n2. Over 6 months"
        #
        # elif len(inputs) == 8:
        #     # Final step: Save to dms.reported.service
        #     try:
        #         assessed_map = {"1": "yes", "2": "no"}
        #         status_map = {"1": "positive", "2": "negative", "3": "refuse"}
        #         tested_map = {"1": "yes", "2": "no", "3": "unknown", "4": "refused"}
        #         results_map = {"1": "positive", "2": "negative", "3": "unknown", "4": "refused"}
        #         test_time_map = {"1": "within_6", "2": "over_6"}
        #
        #         request.env['dms.reported.services'].sudo().create({
        #             'session_id': session_id,
        #             'phone_number': phone_number,
        #             'pin': inputs[0],
        #             'service': "HIV Risk Monitoring",
        #             'ovc_id': inputs[2],
        #             'assessed': assessed_map.get(inputs[3]),
        #             'status': status_map.get(inputs[4]),
        #             'tested': tested_map.get(inputs[5]),
        #             'results': results_map.get(inputs[6]),
        #             'last_test': test_time_map.get(inputs[7]),
        #         })
        #         response = "END Thank you. Your HIV Risk Monitoring data has been recorded."
        #     except Exception as e:
        #         response = f"END Failed to save data: {str(e)}"
        #
        # else:
        #     response = "END Thank you for using our service."
        #
        # return response
