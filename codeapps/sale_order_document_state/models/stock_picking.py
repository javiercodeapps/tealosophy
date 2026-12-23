from odoo import api, fields, models


OV_READY_STATE_SELECTION = [
    ('pending', 'Pendiente'),
    ('ready', 'Listo'),
]


class StockPicking(models.Model):
    _inherit = 'stock.picking'

    ov_ready_state = fields.Selection(
        selection=OV_READY_STATE_SELECTION,
        string='Estado OV',
        default='pending',
        readonly=True,
        copy=False,
        tracking=True,
    )

    @api.model_create_multi
    def create(self, vals_list):
        pickings = super().create(vals_list)
        for picking, vals in zip(pickings, vals_list):
            backorder_source_id = vals.get('backorder_id')
            if not backorder_source_id:
                continue
            source = self.browse(backorder_source_id).sudo()
            if source.ov_ready_state == 'ready' or (
                source.sale_id and source.sale_id._is_preparation_ready()
            ):
                picking.sudo().ov_ready_state = 'ready'
        return pickings
