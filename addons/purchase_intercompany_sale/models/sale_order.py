from odoo import fields, models


class SaleOrder(models.Model):
    _inherit = "sale.order"

    intercompany_purchase_id = fields.Many2one(
        "purchase.order",
        string="Orden de compra origen",
        copy=False,
        readonly=True,
    )
    intercompany_no_invoice = fields.Boolean(
        string="No facturar (intercompañía)",
        copy=False,
    )
