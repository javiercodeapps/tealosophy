from datetime import datetime

from odoo import api, fields, models


class FastrakTrackingEvent(models.Model):
    _name = 'fastrak.tracking.event'
    _description = 'Fastrak: Evento de Seguimiento'
    _order = 'fecha_hora desc, id desc'
    _rec_name = 'estado'

    picking_id = fields.Many2one(
        'stock.picking', string='Albarán', required=True, ondelete='cascade', index=True)
    company_id = fields.Many2one(
        'res.company', string='Compañía', default=lambda self: self.env.company, index=True)
    source = fields.Selection(
        [('api', 'Consulta API'), ('webhook', 'Webhook')],
        string='Origen', required=True, default='api')
    estado = fields.Char(string='Estado')
    codigo_estado = fields.Char(string='Código de Estado')
    fecha = fields.Char(string='Fecha')
    hora = fields.Char(string='Hora')
    fecha_hora = fields.Datetime(string='Fecha y Hora', compute='_compute_fecha_hora', store=True)
    receptor = fields.Char(string='Receptor')
    detalles = fields.Char(string='Detalles')
    fecha_pactada = fields.Char(string='Fecha Pactada')

    @api.depends('fecha', 'hora')
    def _compute_fecha_hora(self):
        """Parsea '01/09/2022' + '15:25' (formato de la API) a datetime naive."""
        for event in self:
            event.fecha_hora = False
            if not event.fecha:
                continue
            raw = '%s %s' % (event.fecha, event.hora or '00:00')
            for fmt in ('%d/%m/%Y %H:%M', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M'):
                try:
                    event.fecha_hora = datetime.strptime(raw, fmt)
                    break
                except ValueError:
                    continue
