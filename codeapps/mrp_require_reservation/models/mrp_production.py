from odoo import _, models
from odoo.exceptions import UserError
from odoo.tools import float_compare, float_is_zero


class MrpProduction(models.Model):
    _inherit = 'mrp.production'

    def _get_required_component_qty(self, move):
        """Cantidad de componente necesaria para la tanda que se produce ahora."""
        self.ensure_one()
        qty_producing = self.qty_producing or self.product_qty
        if float_is_zero(self.product_qty, precision_digits=6):
            return move.product_uom_qty
        return move.product_uom_qty * (qty_producing / self.product_qty)

    def button_mark_done(self):
        """Bloquea la producción si hay componentes sin stock reservado.

        Evita consumir componentes que no llegaron físicamente a la ubicación de
        abastecimiento (ej.: pendientes de la transferencia interna
        WH/Stock Planta → WH/Produccion), lo que dejaría stock negativo.
        Permite producir por tandas: exige reserva proporcional a la cantidad
        que se produce en esta tanda.
        """
        for production in self:
            if production.state in ('cancel', 'done'):
                continue
            missing = []
            for move in production.move_raw_ids.filtered(
                    lambda m: m.state not in ('done', 'cancel') and m.product_uom_qty):
                required = production._get_required_component_qty(move)
                reserved = move.quantity
                if float_compare(required, reserved,
                                 precision_rounding=move.product_uom.rounding) > 0:
                    missing.append(_(
                        '- %s: falta %s %s en %s (reservado: %s)')
                        % (move.product_id.display_name,
                           required - reserved,
                           move.product_uom.name,
                           move.location_id.complete_name,
                           reserved))
            if missing:
                raise UserError(_(
                    'No se puede producir "%(mo)s": componentes sin stock '
                    'reservado en %(loc)s. Valide primero las transferencias de '
                    'reabastecimiento pendientes.\n%(missing)s',
                    mo=production.name,
                    loc=production.location_src_id.complete_name,
                    missing='\n'.join(missing)))
        return super().button_mark_done()
