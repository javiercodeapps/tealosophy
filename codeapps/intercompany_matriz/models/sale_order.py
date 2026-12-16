from odoo import fields, models


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    intercompany_purchase_id = fields.Many2one(
        'purchase.order', string='OC de sucursal', readonly=True, copy=False,
        help='Orden de compra de la sucursal que originó esta orden de venta '
             'en la casa matriz.')

    def _create_invoices(self, final=False, grouped=False):
        moves = super()._create_invoices(final=final, grouped=grouped)
        intercompany = self.filtered('intercompany_purchase_id')
        if not intercompany:
            return moves
        for move in moves:
            so = move.invoice_line_ids.sale_line_ids.order_id
            journal = so.company_id.intercompany_sale_journal_id
            if journal and move.company_id == journal.company_id:
                move.journal_id = journal.id
        return moves
