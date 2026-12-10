from odoo import _, api, fields, models
from odoo.exceptions import UserError


class OmniScalePickingWizard(models.TransientModel):
    _name = 'omni.scale.picking.wizard'
    _description = 'Pesar Producto de Albarán (Balanza)'

    picking_id = fields.Many2one(
        'stock.picking', string='Albarán', required=True)
    barcode = fields.Char(
        string='Código Escaneado', help='Escané el código de barras o referencia interna del producto.')
    scan_error = fields.Char(string='Error de Escaneo')
    move_id = fields.Many2one(
        'stock.move', string='Producto', readonly=True)
    weight = fields.Float(
        string='Peso leído (kg)', digits='Product Unit',
        help='Peso leído de la balanza vía el agente Omni Print.')
    error_msg = fields.Char(string='Aviso', compute='_compute_display')
    product_display = fields.Char(string='Producto', compute='_compute_display')
    expected_qty = fields.Float(string='Esperado', compute='_compute_display', digits='Product Unit')
    done_qty = fields.Float(string='Realizado', compute='_compute_display', digits='Product Unit')
    uom_name = fields.Char(compute='_compute_display')
    is_mass = fields.Boolean(compute='_compute_display')

    @api.depends('move_id')
    def _compute_display(self):
        for wizard in self:
            wizard.error_msg = ''
            if not wizard.move_id:
                wizard.product_display = ''
                wizard.expected_qty = 0
                wizard.done_qty = 0
                wizard.uom_name = ''
                wizard.is_mass = False
                continue
            info = wizard.picking_id._omni_scale_move_info(wizard.move_id)
            wizard.product_display = info['product_name']
            wizard.expected_qty = info['expected_qty']
            wizard.done_qty = info['done_qty']
            wizard.uom_name = info['uom_name']
            wizard.is_mass = info['is_mass']
            if not wizard.is_mass:
                wizard.error_msg = _(
                    'El producto no se mide en masa (kg/g): la balanza no puede '
                    'definir su cantidad.')

    @api.onchange('barcode')
    def _onchange_barcode(self):
        """Al escanear, localiza el move del albarán y carga su ficha."""
        self.move_id = False
        self.scan_error = ''
        move, error = self.picking_id._omni_scale_find_move(self.barcode)
        if error:
            self.scan_error = error
            return
        self.move_id = move

    # ------------------------------------------------------------------
    # Acciones
    # ------------------------------------------------------------------

    def _omni_register(self, accumulate):
        self.ensure_one()
        # El move_id seteado por el onchange no viaja al servidor (campo
        # readonly/invisible se descarta al guardar): se re-resuelve desde el
        # código escaneado.
        move, error = self.picking_id._omni_scale_find_move(self.barcode)
        if error:
            raise UserError(error)
        if self.weight <= 0:
            raise UserError(_(
                'No hay peso leído. Presioné "Tomar Peso" con la balanza '
                'conectada al agente Omni Print.'))
        kg = self.env.ref('uom.product_uom_kgm')
        if not self.picking_id._omni_uom_is_mass(move.uom_id):
            raise UserError(_(
                'El producto no se mide en masa (kg/g); no se puede definir '
                'su cantidad por peso.'))
        qty = kg._compute_quantity(self.weight, move.uom_id, rounding_method='HALF-UP')
        total = move.quantity + qty if accumulate else qty
        move._set_quantity_done(total)
        move.picked = True
        self.weight = 0
        self.barcode = False
        self.move_id = False
        return True

    def action_register_replace(self):
        """Registra el peso como cantidad total del producto (reemplaza)."""
        return self._omni_register(accumulate=False)

    def action_register_add(self):
        """Suma el peso a la cantidad ya registrada (varios bultos)."""
        return self._omni_register(accumulate=True)

    def action_clear_quantity(self):
        """Vuelve a cero la cantidad registrada del producto escaneado."""
        self.ensure_one()
        move, error = self.picking_id._omni_scale_find_move(self.barcode)
        if error:
            raise UserError(error)
        move._set_quantity_done(0)
        move.picked = False
        self.barcode = False
        self.move_id = False
        return True

    def action_close(self):
        return {'type': 'ir.actions.act_window_close'}
