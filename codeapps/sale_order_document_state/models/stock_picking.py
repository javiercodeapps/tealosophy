from odoo import fields, models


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
