from odoo import http
from odoo.http import request


class USSDController(http.Controller):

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

        # Step 1: Ask for PIN
        if text == "":
            response = "CON Weka PIN Yako:"

        # Step 2: Validate PIN → ask for beneficiary number
        elif len(inputs) == 1:
            entered_pin = inputs[0]
            if defined_pin and entered_pin == defined_pin:
                response = "CON Ingiza namba ya Mpokea Huduma:"
            else:
                response = "END PIN iliyo wekwa siyo sahihi au CCW hajasajiliwa."

        # Step 3: Validate beneficiary → show dynamic menus
        elif len(inputs) == 2:
            short_bid = inputs[1]
            beneficiary = request.env['beneficiary.profile'].sudo().search([('short_bid', '=', short_bid)], limit=1)

            if beneficiary:
                menus = request.env['dms.ussd.menu'].sudo().search([('state', '=', 'active')], order='id')
                if menus:
                    response = f"CON {beneficiary.name}, chagua huduma:\n"
                    for index, menu in enumerate(menus, start=1):
                        response += f"{index}. {menu.name}\n"
                else:
                    response = "END Hakuna menu zilizopatikana kwa sasa."
            else:
                response = "END Samahani, namba ya Mpokea Huduma haikupatikana."

        # Step 4: Show filtered services based on menu and beneficiary type
        elif len(inputs) == 3:
            short_bid = inputs[1]
            selected_menu_index = int(inputs[2]) - 1

            # Get the beneficiary
            beneficiary = request.env['beneficiary.profile'].sudo().search([('short_bid', '=', short_bid)], limit=1)
            if not beneficiary:
                response = "END Samahani, namba ya Mpokea Huduma haikupatikana."
                return response

            beneficiary_type = beneficiary.type  # Should be 'Caregiver' or 'Child'

            # Get the selected menu
            menus = request.env['dms.ussd.menu'].sudo().search([('state', '=', 'active')], order='id')
            if 0 <= selected_menu_index < len(menus):
                selected_menu = menus[selected_menu_index]

                # Filter services by menu and beneficiary type
                services = request.env['dms.service.domain'].sudo().search([
                    ('ussd_menu_id', '=', selected_menu.id),
                    ('state', '=', 'active'),
                    ('service_beneficiary', '=', beneficiary_type)
                ])

                if services:
                    response = f"CON Chagua huduma kutoka {selected_menu.name}:\n"
                    for index, service in enumerate(services, start=1):
                        response += f"{index}. {service.name}\n"
                else:
                    response = "END Hakuna huduma zinazopatikana kwa aina ya mpokea huduma huyu."
            else:
                response = "END Chaguo la menu halipo sahihi."

        else:
            response = "END Hatua haijatambuliwa."

        return response
