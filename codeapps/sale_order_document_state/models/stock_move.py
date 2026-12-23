from odoo import models


class StockMove(models.Model):
    _inherit = 'stock.move'

    def _assign_picking_post_process(self, new=False):
        res = super()._assign_picking_post_process(new=new)
        moves = self.sudo()
        pickings = moves.mapped('picking_id').filtered(
            lambda p: p.ov_ready_state != 'ready'
        )
        for picking in pickings:
            picking_moves = moves.filtered(lambda m: m.picking_id == picking)
            origin_pickings = picking_moves.move_orig_ids.picking_id
            sale_orders = (
                picking_moves.sale_line_id.order_id
                | origin_pickings.sale_id
            )
            if (
                origin_pickings.filtered(lambda p: p.ov_ready_state == 'ready')
                or any(order._is_preparation_ready() for order in sale_orders)
            ):
                picking.ov_ready_state = 'ready'
        return res
