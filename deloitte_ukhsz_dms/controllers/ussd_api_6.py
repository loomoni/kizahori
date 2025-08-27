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

        # Step 4: If selected menu is monthly_service → ask "ndio/hapana"
        elif len(inputs) == 3:
            short_bid = inputs[1]
            selected_menu_index = int(inputs[2]) - 1

            beneficiary = request.env['beneficiary.profile'].sudo().search([('short_bid', '=', short_bid)], limit=1)
            menus = request.env['dms.ussd.menu'].sudo().search([('state', '=', 'active')], order='id')

            if not beneficiary:
                response = "END Samahani, namba ya Mpokea Huduma haikupatikana."
            elif 0 <= selected_menu_index < len(menus):
                selected_menu = menus[selected_menu_index]

                if selected_menu.monthly_service:
                    response = f"CON {beneficiary.name} amepata huduma mwezi huu?\n1. Ndio\n2. Hapana"
                else:
                    # Skip to Step 5
                    beneficiary_type = beneficiary.type
                    services = request.env['dms.service.domain'].sudo().search([
                        ('ussd_menu_id', '=', selected_menu.id),
                        ('state', '=', 'active'),
                        ('service_beneficiary', '=', beneficiary_type.lower())  # Use lower() if DB uses lowercase
                    ])

                    if services:
                        response = f"CON Chagua huduma kutoka {selected_menu.name}:\n"
                        for index, service in enumerate(services, start=1):
                            response += f"{index}. {service.name}\n"
                    else:
                        response = "END Hakuna huduma zinazopatikana kwa aina ya mpokea huduma huyu."
            else:
                response = "END Chaguo la menu halipo sahihi."

        # Step 5: Monthly service answer is "Ndio" or "Hapana" → show filtered services
        elif len(inputs) == 4:
            short_bid = inputs[1]
            selected_menu_index = int(inputs[2]) - 1
            monthly_response = inputs[3]

            beneficiary = request.env['beneficiary.profile'].sudo().search([('short_bid', '=', short_bid)], limit=1)
            menus = request.env['dms.ussd.menu'].sudo().search([('state', '=', 'active')], order='id')

            if not beneficiary:
                response = "END Samahani, namba ya Mpokea Huduma haikupatikana."
            elif 0 <= selected_menu_index < len(menus):
                selected_menu = menus[selected_menu_index]
                beneficiary_type = beneficiary.type

                services = request.env['dms.service.domain'].sudo().search([
                    ('ussd_menu_id', '=', selected_menu.id),
                    ('state', '=', 'active'),
                    ('service_beneficiary', '=', beneficiary_type.lower())
                ])

                if services:
                    response = f"CON Chagua huduma kutoka {selected_menu.name}:\n"
                    for index, service in enumerate(services, start=1):
                        response += f"{index}. {service.name}\n"
                else:
                    response = "END Hakuna huduma zinazopatikana kwa aina ya mpokea huduma huyu."
            else:
                response = "END Chaguo la menu halipo sahihi."

        # Step 6: After selecting service → show subdomain options
        elif len(inputs) == 5:
            short_bid = inputs[1]
            selected_menu_index = int(inputs[2]) - 1
            service_index = int(inputs[4]) - 1

            beneficiary = request.env['beneficiary.profile'].sudo().search([('short_bid', '=', short_bid)], limit=1)
            menus = request.env['dms.ussd.menu'].sudo().search([('state', '=', 'active')], order='id')

            if not beneficiary or not (0 <= selected_menu_index < len(menus)):
                response = "END Hatua haijatambuliwa."
            else:
                selected_menu = menus[selected_menu_index]
                beneficiary_type = beneficiary.type
                hiv_status = 'positive' if beneficiary.ctc_id else 'negative'
                sex = beneficiary.sex
                services = request.env['dms.service.domain'].sudo().search([
                    ('ussd_menu_id', '=', selected_menu.id),
                    ('state', '=', 'active'),
                    ('service_beneficiary', '=', beneficiary_type.lower())
                ])

                if 0 <= service_index < len(services):
                    selected_service = services[service_index]

                    # Filter subdomains by beneficiary type or 'All'
                    subdomains = request.env['dms.service.subdomain'].sudo().search([
                        ('service_domain_id', '=', selected_service.id),
                        ('state', '=', 'active'),
                        ('service_beneficiary', 'in', ['All', beneficiary_type.lower()]),
                        ('sex', 'in', ['All', sex]),
                        ('hiv_status', 'in', ['All', hiv_status])
                    ])

                    if subdomains:
                        response = f"CON Chagua huduma {selected_service.name}:\n"
                        for index, sub in enumerate(subdomains, start=1):
                            response += f"{index}. {sub.name}\n"
                    else:
                        response = "END Hakuna huduma zilizopo kwa huduma hii."
                else:
                    response = "END Huduma uliyochagua haipo sahihi."

        else:
            response = "END Hatua haijatambuliwa."

        return response
