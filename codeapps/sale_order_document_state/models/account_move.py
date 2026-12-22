from odoo import models


class AccountMove(models.Model):
    _inherit = 'account.move'

    def _compute_payment_state(self):
        res = super()._compute_payment_state()
        paid_invoices = self.filtered(
            lambda move: move.move_type in ('out_invoice', 'out_receipt')
            and move.payment_state in ('paid', 'in_payment')
        )
        if paid_invoices:
            sale_orders = paid_invoices.line_ids.sale_line_ids.order_id
            sale_orders._mark_derived_documents_ready()
        return res
