from odoo import _, models


class StockPicking(models.Model):
    _inherit = 'stock.picking'

    def _omni_scale_find_move(self, barcode):
        """Busca el move pendiente del albarán que coincida con el código escaneado.

        Devuelve (move, mensaje_de_error); move es False si no hubo coincidencia.
        """
        self.ensure_one()
        barcode = (barcode or '').strip()
        if not barcode:
            return False, _('Escaneé o ingrese el código del producto.')
        product = self.env['product.product'].search([
            '|', ('barcode', '=', barcode), ('default_code', '=', barcode),
        ], limit=1)
        if not product:
            return False, _('No se encontró un producto con el código "%s".') % barcode
        moves = self.move_ids.filtered(
            lambda m: m.product_id == product
            and m.state not in ('done', 'cancel')
            and m.product_uom_qty)
        if not moves:
            return False, _('"%s" no es un producto pendiente de este albarán.') % product.display_name
        return moves[0], ''

    def _omni_uom_is_mass(self, uom):
        """True si la unidad pertenece a la familia de masa (g/kg/t/oz/lb).

        En Odoo 20 no existen categorías de UoM: la familia se verifica por el
        parent_path (gram es la unidad de referencia de la familia).
        """
        gram = self.env.ref('uom.product_uom_gram')
        return bool(
            uom and uom.parent_path and gram.parent_path
            and uom.parent_path.startswith(gram.parent_path))

    def _omni_scale_move_info(self, move):
        """Datos del producto para mostrar en el wizard (serializables por RPC)."""
        self.ensure_one()
        return {
            'move_id': move.id,
            'product_name': move.product_id.display_name,
            'uom_name': move.uom_id.name,
            'expected_qty': move.product_uom_qty,
            'done_qty': move.quantity,
            'is_mass': self._omni_uom_is_mass(move.uom_id),
        }

    def action_omni_scale_wizard(self):
        """Abre el wizard de escaneo + pesaje de productos del albarán."""
        self.ensure_one()
        if self.state in ('done', 'cancel'):
            return {}
        return {
            'type': 'ir.actions.act_window',
            'name': _('Pesar Producto (Balanza)'),
            'res_model': 'omni.scale.picking.wizard',
            'view_mode': 'form',
            'view_id': self.env.ref('omni_print_stock.omni_scale_wizard_view_form').id,
            'target': 'new',
            'context': {'default_picking_id': self.id},
        }
