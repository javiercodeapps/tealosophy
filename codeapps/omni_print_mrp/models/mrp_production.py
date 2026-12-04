from odoo import _, models


class MrpProduction(models.Model):
    _inherit = 'mrp.production'

    def _omni_scale_find_component(self, barcode):
        """Busca el componente pendiente del MO que coincida con el código escaneado.

        Devuelve (move, mensaje_de_error); move es False si no hubo coincidencia.
        """
        self.ensure_one()
        barcode = (barcode or '').strip()
        if not barcode:
            return False, _('Escaneé o ingrese el código del componente.')
        product = self.env['product.product'].search([
            '|', ('barcode', '=', barcode), ('default_code', '=', barcode),
        ], limit=1)
        if not product:
            return False, _('No se encontró un producto con el código "%s".') % barcode
        moves = self.move_raw_ids.filtered(
            lambda m: m.product_id == product
            and m.state not in ('done', 'cancel')
            and m.product_uom_qty)
        if not moves:
            return False, _('"%s" no es un componente pendiente de esta orden de producción.') % product.display_name
        return moves[0], ''

    def _omni_scale_component_info(self, move):
        """Datos del componente para mostrar en el wizard (serializables por RPC)."""
        self.ensure_one()
        return {
            'move_id': move.id,
            'product_name': move.product_id.display_name,
            'uom_name': move.uom_id.name,
            'expected_qty': move.product_uom_qty,
            'consumed_qty': move.quantity,
            'is_mass': move.product_uom.category_id == self.env.ref(
                'uom.product_uom_categ_kgm').category_id if move.product_uom else False,
        }

    def action_omni_scale_wizard(self):
        """Abre el wizard de escaneo + pesaje de componentes."""
        self.ensure_one()
        if self.state in ('done', 'cancel'):
            return {}
        return {
            'type': 'ir.actions.act_window',
            'name': _('Pesar Componente (Balanza)'),
            'res_model': 'omni.scale.wizard',
            'view_mode': 'form',
            'view_id': self.env.ref('omni_print_mrp.omni_scale_wizard_view_form').id,
            'target': 'new',
            'context': {'default_production_id': self.id},
        }
