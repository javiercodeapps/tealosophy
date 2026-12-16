from odoo import _, api, fields, models
from odoo.exceptions import UserError


class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    intercompany_sale_id = fields.Many2one(
        'sale.order', string='OV en casa matriz', readonly=True, copy=False,
        help='Orden de venta generada automáticamente en la casa matriz '
             'a partir de esta orden de compra.')

    def button_confirm(self):
        res = super().button_confirm()
        for order in self:
            order._intercompany_matriz_create_sale()
        return res

    # ------------------------------------------------------------------
    # Intercompany
    # ------------------------------------------------------------------

    def _intercompany_matriz_company(self):
        """La compañía matriz si el proveedor de la OC es su partner; si no, vacío."""
        self.ensure_one()
        if self.company_id.casa_matriz:
            return self.env['res.company']
        vendor = self.partner_id.commercial_partner_id
        return self.env['res.company'].sudo().search([
            ('casa_matriz', '=', True),
            ('partner_id', '=', vendor.id),
        ], limit=1)

    def _intercompany_matriz_create_sale(self):
        self.ensure_one()
        if self.intercompany_sale_id:
            return
        matriz = self._intercompany_matriz_company()
        if not matriz:
            return
        same_vat = self.env['res.company']._intercompany_same_vat(
            self.company_id._intercompany_vat(), matriz._intercompany_vat())
        order_vals = {
            'company_id': matriz.id,
            'partner_id': self.company_id.partner_id.id,
            'origin': self.name,
            'intercompany_purchase_id': self.id,
            'order_line': [
                (0, 0, self._intercompany_prepare_sale_line_vals(line, matriz, same_vat))
                for line in self.order_line
                if line.display_type == 'product'
            ],
        }
        sale_order = self.env['sale.order'].sudo().create(order_vals)
        self.intercompany_sale_id = sale_order.id
        sale_order.message_post(body=_(
            'Orden de venta generada automáticamente por la orden de compra '
            '%s de la sucursal %s.') % (self.name, self.company_id.name))
        if same_vat:
            sale_order.message_post(body=_(
                'La sucursal comparte CUIT con la casa matriz: la OV se generó '
                'con precio 0 en sus líneas y sus facturas usarán el diario de '
                'ventas intercompany.'))
        try:
            with self.env.cr.savepoint():
                sale_order.with_company(matriz).action_confirm()
        except (UserError, Exception) as error:
            # La confirmación de la OC no debe romperse si la OV no pudo
            # confirmarse (falta de stock, rutas, etc.): queda en borrador.
            self.sudo().message_post(body=_(
                'No se pudo confirmar automáticamente la orden de venta %s '
                'en la casa matriz: %s') % (sale_order.name, error))

    def _intercompany_prepare_sale_line_vals(self, po_line, matriz, same_vat):
        """Valores de la línea de OV a partir de la línea de OC."""
        self.ensure_one()
        if same_vat:
            price_unit = 0.0
        else:
            date = self.date_order or fields.Date.context_today(self)
            price_unit = po_line.price_unit
            if po_line.currency_id != matriz.currency_id:
                price_unit = po_line.currency_id._convert(
                    price_unit, matriz.currency_id, matriz, date)
        return {
            'product_id': po_line.product_id.id,
            'product_uom_qty': po_line.product_qty,
            'product_uom_id': po_line.product_uom.id,
            'price_unit': price_unit,
        }

    def action_view_intercompany_sale(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('OV en casa matriz'),
            'res_model': 'sale.order',
            'view_mode': 'form',
            'res_id': self.intercompany_sale_id.id,
        }
