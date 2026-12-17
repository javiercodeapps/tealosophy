from odoo import fields, models


class PosConfig(models.Model):
    _inherit = 'pos.config'

    discount_reason = fields.Boolean(
        string="Allow POS Discount Reason",
        default=False,
        help="Ask the cashier for a discount reason when a discount is applied to an order line.",
    )
    discount_reason_required = fields.Boolean(
        string="Restrict Payment When Not Set Discount Reason",
        default=False,
        help="Block order validation if an order line with a discount has no discount reason.",
    )
    discount_reason_virtual_keyboard = fields.Boolean(
        string="Virtual Keyboard",
        default=False,
        help="Show an on-screen keyboard in the discount reason popup.",
    )
