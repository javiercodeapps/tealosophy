import re

from odoo import _, api, fields, models


class ResCompany(models.Model):
    _inherit = 'res.company'

    casa_matriz = fields.Boolean(
        string='Casa matriz',
        help='Marca esta compañía como casa matriz del grupo. Las demás '
             'compañías (sucursales) le compran y sus órdenes de compra '
             'generan órdenes de venta en esta compañía.')
    intercompany_sale_journal_id = fields.Many2one(
        'account.journal', string='Diario de ventas intercompany',
        domain=[('type', '=', 'sale')],
        help='Diario de ventas a usar en las facturas de las órdenes de venta '
             'generadas desde órdenes de compra de sucursales. Dejar vacío para '
             'usar el diario por defecto de la compañía.')

    def _intercompany_vat(self):
        """CUIT normalizado (solo dígitos) de la compañía."""
        self.ensure_one()
        return re.sub(r'\D', '', self.partner_id.vat or '')

    @api.model
    def _intercompany_same_vat(self, vat_a, vat_b):
        return bool(vat_a and vat_b and vat_a == vat_b)
