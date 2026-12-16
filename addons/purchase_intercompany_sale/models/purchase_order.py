from odoo import _, api, fields, models
from odoo.exceptions import UserError


class PurchaseOrder(models.Model):
    _inherit = "purchase.order"

    intercompany_sale_id = fields.Many2one(
        "sale.order",
        string="Orden de venta intercompañía",
        copy=False,
        readonly=True,
    )
    can_copy_as_intercompany = fields.Boolean(compute="_compute_can_copy_as_intercompany")

    @api.depends("state", "partner_id.vat", "company_id")
    def _compute_can_copy_as_intercompany(self):
        for order in self:
            order.can_copy_as_intercompany = (
                order.state == "purchase"
                and bool(order._get_intercompany_company())
            )

    def _get_intercompany_company(self):
        """Compañía del proveedor, identificada por CUIT/VAT.

        Devuelve la compañía cuya vat coincide con la del proveedor, siempre
        que no sea la compañía de la propia orden de compra.
        """
        self.ensure_one()
        vat = (self.partner_id.commercial_partner_id.vat or "").strip()
        if not vat:
            return self.env["res.company"]
        return self.env["res.company"].search(
            [("vat", "=", vat), ("id", "!=", self.company_id.id)], limit=1
        )

    def action_copy_as_intercompany_sale(self):
        self.ensure_one()
        if self.state != "purchase":
            raise UserError(_("Solo se puede copiar una orden de compra confirmada."))
        target_company = self._get_intercompany_company()
        if not target_company:
            raise UserError(
                _("El proveedor de esta orden de compra no corresponde a otra "
                  "compañía de la base (comparación por CUIT).")
            )
        if self.intercompany_sale_id and self.intercompany_sale_id.state != "cancel":
            return self._action_view_intercompany_sale()

        same_cuit = target_company.vat == self.company_id.vat
        SaleOrder = self.env["sale.order"].sudo().with_company(target_company)
        so_vals = {
            "company_id": target_company.id,
            "partner_id": self.company_id.partner_id.id,
            "client_order_ref": self.name,
            "origin": self.name,
            "intercompany_purchase_id": self.id,
            "intercompany_no_invoice": same_cuit,
            "order_line": [
                fields.Command.create(line._prepare_intercompany_sale_line_vals(
                    target_company, same_cuit
                ))
                for line in self.order_line.filtered(
                    lambda l: l.display_type == "product"
                )
            ],
        }
        sale_order = SaleOrder.create(so_vals)
        sale_order.action_confirm()
        self.intercompany_sale_id = sale_order.id
        return self._action_view_intercompany_sale()

    def _action_view_intercompany_sale(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "res_model": "sale.order",
            "res_id": self.intercompany_sale_id.id,
            "view_mode": "form",
            "target": "current",
        }


class PurchaseOrderLine(models.Model):
    _inherit = "purchase.order.line"

    def _prepare_intercompany_sale_line_vals(self, target_company, same_cuit):
        self.ensure_one()
        taxes = self.product_id.taxes_id.filtered(
            lambda t: t.company_id == target_company
        )
        return {
            "product_id": self.product_id.id,
            "product_uom_qty": self.product_qty,
            "product_uom_id": self.uom_id.id,
            "price_unit": 0.0 if same_cuit else self.price_unit,
            "tax_ids": [fields.Command.set(taxes.ids)],
        }
