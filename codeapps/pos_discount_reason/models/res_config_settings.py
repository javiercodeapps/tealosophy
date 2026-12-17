from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    pos_discount_reason = fields.Boolean(
        string="Allow POS Discount Reason",
        related='pos_config_id.discount_reason',
        readonly=False,
    )
    pos_discount_reason_required = fields.Boolean(
        string="Restrict Payment When Not Set Discount Reason",
        related='pos_config_id.discount_reason_required',
        readonly=False,
    )
    pos_discount_reason_virtual_keyboard = fields.Boolean(
        string="Virtual Keyboard",
        related='pos_config_id.discount_reason_virtual_keyboard',
        readonly=False,
    )
