import stdnum.ar

from odoo import _, models
from odoo.exceptions import UserError

AR_CUIT_AFIP_CODE = "80"


class ResPartner(models.Model):
    _inherit = "res.partner"

    def button_update_data_from_afip(self):
        """Update the partner from the ARCA padron without the selection wizard.

        Meant to be called from the PoS partner form dialog: the client closes
        the dialog when this returns, so it re-reads the updated data.
        """
        self.ensure_one()
        if not self.vat:
            raise UserError(_("Please set the CUIT before updating the data from ARCA."))
        self._ensure_ar_cuit_identifier()
        values = self.get_data_from_padron_afip()
        # Same normalization the update wizard applies: empty strings become
        # False and text fields get title case according to the system parameter.
        parameter = self.env["ir.config_parameter"].sudo().get_str("use_title_case_on_padron_afip")
        title_case = parameter not in ("False", "0")
        vals = {}
        for key, new_value in values.items():
            if new_value == "":
                new_value = False
            if title_case and key in ("name", "city", "street"):
                new_value = new_value and new_value.title()
            old_value = self[key]
            if key in ("impuestos_padron", "actividades_padron"):
                if old_value.ids != new_value:
                    vals[key] = [(6, 0, new_value)]
            elif key in ("state_id", "l10n_ar_afip_responsibility_type_id"):
                if old_value.id != new_value:
                    vals[key] = new_value
            elif new_value and old_value != new_value:
                vals[key] = new_value
        if vals:
            self.write(vals)
        return {"type": "ir.actions.act_window_close"}

    def _ensure_ar_cuit_identifier(self):
        """Make sure the CUIT typed in the VAT field is recognized as such.

        In Odoo 20 the AFIP CUIT code ('80') is derived from the additional
        identifiers or from an Argentine address. When the contact has no
        country, the CUIT is not recognized; in that case we default the
        country to Argentina. If the address has another country set, we
        register the CUIT as an AR_CUIT additional identifier instead (same
        as using the identifiers button on the contact form).
        """
        self.ensure_one()
        if self.l10n_ar_afip_code == AR_CUIT_AFIP_CODE:
            return
        vat = (self.vat or "").replace("-", "").strip()
        if len(vat) != 11 or not vat.isdigit():
            raise UserError(
                _("The ARCA padron can only be queried with a CUIT. Please set a valid CUIT on the contact.")
            )
        try:
            stdnum.ar.cuit.validate(vat)
        except Exception:
            raise UserError(
                _("The CUIT %s is not valid, please correct it before updating from ARCA.", self.vat)
            )
        if not self.country_id:
            self.country_id = self.env.ref("base.ar")
        if self.l10n_ar_afip_code != AR_CUIT_AFIP_CODE:
            self.write(
                {
                    "additional_identifiers": {
                        **(self.additional_identifiers or {}),
                        "AR_CUIT": vat,
                    },
                }
            )
