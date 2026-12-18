from odoo import api, fields, models

CHUNK_SIZE = 20


class ResPartner(models.Model):
    _inherit = 'res.partner'

    on_time_rate = fields.Float(
        "On-Time Delivery Rate", compute='_compute_on_time_rate',
        store=True, compute_sudo=True)

    def _compute_on_time_rate(self):
        """Recalcula el % de entrega a tiempo por lotes.

        Sin @api.depends: al redefinir el compute sin el decorador, el campo
        deja de invalidarse con cada línea de compra y su valor sólo cambia
        aquí o desde el cron diario. El algoritmo es el original de
        purchase_stock; se procesa en lotes porque en la instalación puede
        pedirse el cálculo de todos los partners de la base.
        """
        partners = self
        while partners:
            chunk, partners = partners[:CHUNK_SIZE], partners[CHUNK_SIZE:]
            super(ResPartner, chunk)._compute_on_time_rate()

    @api.model
    def _cron_update_on_time_rate(self):
        """Refresca el % de entrega a tiempo de los proveedores con compras.

        Un commit por lote: la consulta es costosa con proveedores de mucho
        historial y así no se arman transacciones largas.
        """
        partners = self.search([('purchase_line_ids', '!=', False)], order='id')
        for i in range(0, len(partners), CHUNK_SIZE):
            partners[i:i + CHUNK_SIZE]._compute_on_time_rate()
            self.env.cr.commit()
