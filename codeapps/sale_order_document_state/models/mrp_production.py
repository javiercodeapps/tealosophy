from odoo import fields, models

from .stock_picking import OV_READY_STATE_SELECTION


class MrpProduction(models.Model):
    _inherit = 'mrp.production'

    ov_ready_state = fields.Selection(
        selection=OV_READY_STATE_SELECTION,
        string='Estado OV',
        default='pending',
        readonly=True,
        copy=False,
        tracking=True,
    )
