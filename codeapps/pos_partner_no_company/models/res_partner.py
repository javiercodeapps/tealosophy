from odoo import models


class ResPartner(models.Model):
    _inherit = "res.partner"

    def action_open_partner_view(self):
        action = super().action_open_partner_view()
        # Contacts created from the PoS should not be assigned to the session
        # company: leaving the company empty keeps the contact shared, so it
        # can be selected from every company.
        action["context"] = {**(action.get("context") or {}), "default_company_id": False}
        return action
