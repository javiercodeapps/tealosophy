from odoo import api, fields, models


class PosOrderLine(models.Model):
    _inherit = 'pos.order.line'

    discount_reason = fields.Char(string="Discount Reason")

    @api.model
    def _load_pos_data_fields(self, config):
        fields = super()._load_pos_data_fields(config)
        if 'discount_reason' not in fields:
            fields.append('discount_reason')
        return fields
