from odoo import _, fields, models


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    preparation_authorized = fields.Boolean(
        string='Preparación autorizada',
        copy=False,
        readonly=True,
    )

    def action_authorize_preparation(self):
        self.ensure_one()
        if not self.preparation_authorized:
            self.write({'preparation_authorized': True})
        self._mark_derived_documents_ready()
        self.message_post(
            body=_('Preparación autorizada por %s.', self.env.user.name),
        )
        return True

    def _is_preparation_ready(self):
        """Return True when the OV's derived documents should be Listo."""
        self.ensure_one()
        if self.preparation_authorized:
            return True
        return any(
            invoice.payment_state in ('paid', 'in_payment')
            for invoice in self.invoice_ids
            if invoice.move_type in ('out_invoice', 'out_receipt')
        )

    def _mark_derived_documents_ready(self):
        """Pass to Listo every picking (preparation/delivery) and MO of the OV."""
        for order in self.sudo():
            pickings = order.picking_ids.filtered(lambda p: p.ov_ready_state != 'ready')
            pickings.write({'ov_ready_state': 'ready'})
            productions = order.mrp_production_ids.filtered(lambda m: m.ov_ready_state != 'ready')
            productions.write({'ov_ready_state': 'ready'})
