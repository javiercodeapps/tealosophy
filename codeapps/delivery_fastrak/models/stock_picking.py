import base64
import logging
import re
import unicodedata
from datetime import datetime

from odoo import _, api, fields, models
from odoo.exceptions import UserError

from .fastrak_client import FastrakApiError

_logger = logging.getLogger(__name__)

FASTRAK_STATES = [
    ('no_guia', 'Sin guía'),
    ('creado', 'Creado'),
    ('en_proceso', 'En proceso'),
    ('en_transito', 'En tránsito'),
    ('en_reparto', 'En reparto'),
    ('entregado', 'Entregado'),
    ('incidencia', 'Con incidencia'),
]

FASTRAK_LABEL_TEMPLATE = 'ETIQUETA_10X15_BULTOS_FASTTRACK'
FASTRAK_FINAL_STATES = ['entregado', 'incidencia']


def fastrak_strip_accents(text):
    return ''.join(
        char for char in unicodedata.normalize('NFD', text or '')
        if unicodedata.category(char) != 'Mn'
    )


def fastrak_map_state(estado):
    """Mapea un estado textual de Fastrak al estado interno del módulo."""
    text = fastrak_strip_accents((estado or '').lower())
    if 'entreg' in text or text == 'pod':
        return 'entregado'
    if any(word in text for word in ('cancel', 'anulad', 'devoluc', 'incid', 'demor', 'suspend', 'rechaz')):
        return 'incidencia'
    if 'reparto' in text:
        return 'en_reparto'
    if 'transito' in text:
        return 'en_transito'
    if any(word in text for word in ('confirmad', 'ingres', 'recepcion', 'origen')):
        return 'creado'
    return 'en_proceso'


def fastrak_map_provincia(state):
    """Devuelve la provincia con el formato del catálogo de Fastrak (/v2/provincias).

    Fastrak exige nombres exactos, sin acentos ("BUENOS AIRES", "CORDOBA"),
    y CABA se escribe "C.A.B.A." (en Odoo es "Ciudad Autónoma de Buenos Aires").
    """
    if not state:
        return ''
    text = fastrak_strip_accents(state.name or '').upper().strip()
    if state.code == 'AR-C' or 'AUTONOMA' in text or 'CAPITAL FEDERAL' in text:
        return 'C.A.B.A.'
    if text.startswith('TIERRA DEL FUEGO'):
        # Odoo usa el nombre completo "Tierra del Fuego, Antártida e Islas
        # del Atlántico Sur"; Fastrak cataloga la provincia como TIERRA DEL FUEGO.
        return 'TIERRA DEL FUEGO'
    return text


def fastrak_partner_field(record, field_name, default=''):
    """Lee un campo del partner tolerando builds de Odoo donde el campo ya no exista
    (ej.: ``mobile`` fue consolidado en ``phone`` en Odoo 20)."""
    return record[field_name] if field_name in record._fields else default


def fastrak_split_street(street):
    """Separa una dirección en (calle, altura). Ej.: 'Av. Siempre Viva 742'."""
    street = (street or '').strip()
    if not street:
        return '', ''
    match = re.match(r'^(?P<calle>.*?)\s+(?P<altura>\d+[-\s]?[a-zA-Z]{0,2})\s*$', street)
    if match:
        return match.group('calle').strip(), match.group('altura').replace(' ', '')
    return street, 'S/N'


class StockPicking(models.Model):
    _inherit = 'stock.picking'

    fastrak_guia = fields.Char(
        string='Número de Guía Fastrak', index=True, copy=False,
        help='Número de guía oficial asignado por FastTrack al despacho.')
    fastrak_state = fields.Selection(
        FASTRAK_STATES, string='Estado Fastrak', default='no_guia', copy=False, tracking=True)
    fastrak_last_update = fields.Datetime(
        string='Última Actualización Fastrak', copy=False, readonly=True)
    fastrak_fragil = fields.Boolean(string='Mercadería Frágil', copy=False)
    fastrak_valor_declarado = fields.Float(
        string='Valor Declarado', copy=False,
        help='Valor declarado para el seguro del envío.')
    fastrak_observaciones = fields.Char(string='Observaciones para Fastrak', copy=False)
    fastrak_label_attachment_id = fields.Many2one(
        'ir.attachment', string='Etiqueta Fastrak', copy=False, readonly=True)
    fastrak_event_ids = fields.One2many(
        'fastrak.tracking.event', 'picking_id', string='Historial de Seguimiento')
    fastrak_event_count = fields.Integer(compute='_compute_fastrak_event_count')
    fastrak_missing_data = fields.Text(
        compute='_compute_fastrak_missing_data',
        help='Datos del destinatario requeridos por Fastrak que faltan completar.')

    # ------------------------------------------------------------------
    # Computes
    # ------------------------------------------------------------------

    @api.depends('fastrak_event_ids')
    def _compute_fastrak_event_count(self):
        for picking in self:
            picking.fastrak_event_count = len(picking.fastrak_event_ids)

    @api.depends('partner_id.name', 'partner_id.street', 'partner_id.city',
                 'partner_id.state_id', 'partner_id.zip')
    def _compute_fastrak_missing_data(self):
        for picking in self:
            missing = picking._fastrak_get_missing_data()
            picking.fastrak_missing_data = '\n'.join('- %s' % item for item in missing)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _fastrak_company(self):
        self.ensure_one()
        return self.company_id or self.env.company

    def _fastrak_client(self):
        self.ensure_one()
        company = self._fastrak_company()
        if not company.fastrak_api_token:
            raise UserError(_(
                'Configure el token de la API de Fastrak en '
                'Ajustes > General Settings > Fastrak.'))
        if not company.fastrak_codigo_sucursal:
            raise UserError(_(
                'Configure el código de sucursal de Fastrak en '
                'Ajustes > General Settings > Fastrak.'))
        return company.fastrak_client()

    def _fastrak_delivery_partner(self):
        self.ensure_one()
        return self.partner_id or self.env['res.partner']

    def _fastrak_weight(self):
        """Peso total del despacho en kg (entero, como espera la API)."""
        self.ensure_one()
        weight = self.shipping_weight or 0
        if not weight:
            weight = self._fastrak_company().fastrak_default_weight or 0
        return max(int(round(weight)), 1)

    def _fastrak_package_count(self):
        """Cantidad de bultos: paquetes armados, o 1 si la mercadería va suelta."""
        self.ensure_one()
        packages = set()
        for move_line in self.move_line_ids:
            package = move_line.result_package_id or move_line.package_id
            if package:
                packages.add(package.id)
        return len(packages) or 1

    def _fastrak_description(self):
        self.ensure_one()
        names = []
        for move in self.move_ids.filtered(lambda m: m.product_id):
            names.append(move.product_id.display_name)
        description = ', '.join(names[:5])
        if len(names) > 5:
            description += _(' (y %s más)') % (len(names) - 5)
        return description[:200] or 'Mercadería general'

    def _fastrak_prepare_product(self):
        """Producto/bulto para /v2/guias.

        El spec OpenAPI marca ``dimensiones`` como opcional, pero el ambiente
        de producción de FastTrack lo rechaza con:
        "El array dimenciones es requerido para el producto en posicion: 1".
        Enviamos dimensiones por defecto (cm) para cumplir el validador real.
        """
        self.ensure_one()
        return {
            'bultos': self._fastrak_package_count(),
            'peso': self._fastrak_weight(),
            'descripcion': self._fastrak_description(),
            'dimensiones': {
                'alto': 10.0,
                'largo': 10.0,
                'profundidad': 10.0,
            },
        }

    def _fastrak_get_missing_data(self):
        """Datos requeridos por Fastrak (/v2/guias) que faltan en el albarán.

        La API exige: destinatario, calle, altura, localidad, provincia y CP.
        """
        self.ensure_one()
        partner = self._fastrak_delivery_partner()
        missing = []
        if not partner.name:
            missing.append(_('Nombre del destinatario'))
        calle, altura = fastrak_split_street(partner.street)
        if not calle or altura == 'S/N':
            missing.append(_('Calle y altura de la dirección'))
        if not partner.city:
            missing.append(_('Localidad'))
        if not partner.state_id:
            missing.append(_('Provincia'))
        if not partner.zip:
            missing.append(_('Código postal'))
        return missing

    def _fastrak_prepare_guide_payload(self):
        """Arma el payload para POST /v2/guias a partir del albarán."""
        self.ensure_one()
        missing = self._fastrak_get_missing_data()
        if missing:
            raise UserError(
                _('No se puede generar la guía Fastrak, faltan datos del destinatario:\n%s')
                % '\n'.join('- %s' % item for item in missing))
        partner = self._fastrak_delivery_partner()
        comercial = partner.commercial_partner_id or partner
        calle, altura = fastrak_split_street(partner.street)
        company = self._fastrak_company()
        valor_declarado = self.fastrak_valor_declarado
        if not valor_declarado:
            valor_declarado = company.fastrak_default_value or 0
        return {
            'codigo_sucursal': company.fastrak_codigo_sucursal,
            'codigo_servicio': company.fastrak_codigo_servicio or '004',
            'fragil': bool(self.fastrak_fragil),
            'internacional': False,
            'valor_declarado': valor_declarado,
            'isInversa': False,
            'pago_en': company.fastrak_pago_en or 'ORIGEN',
            'tipo_operacion': company.fastrak_tipo_operacion or 'ENTREGA PAQUETERIA',
            'is_urgente': False,
            'remito': self.name or '',
            'observaciones': self.fastrak_observaciones or '',
            'comprador': {
                'empresa': comercial.name or 'Particular',
                'destinatario': partner.name or comercial.name or 'Particular',
                'calle': calle,
                'altura': altura,
                'piso': '',
                'dpto': '',
                'localidad': partner.city or '',
                'provincia': fastrak_map_provincia(partner.state_id),
                'cp': partner.zip or '',
                'email': partner.email or '',
                'celular': fastrak_partner_field(partner, 'mobile') or partner.phone or '',
                'cuit': partner.vat or '',
                'info_adicional_1': fastrak_partner_field(partner, 'street2', ''),
            },
            'productos': [self._fastrak_prepare_product()],
        }

    def _fastrak_register_events(self, events, source='api'):
        """Registra eventos de seguimiento nuevos y actualiza el estado del envío."""
        self.ensure_one()
        existing = set(
            self.fastrak_event_ids.mapped(
                lambda e: (str(e.codigo_estado or ''), e.fecha or '', e.hora or '')))
        new_vals = []
        for event in events:
            key = (str(event.get('codigo_estado') or ''), event.get('fecha') or '', event.get('hora') or '')
            if key in existing:
                continue
            new_vals.append({
                'picking_id': self.id,
                'source': source,
                'estado': event.get('estado'),
                'codigo_estado': str(event.get('codigo_estado') or ''),
                'fecha': event.get('fecha'),
                'hora': event.get('hora'),
                'receptor': event.get('receptor'),
                'detalles': event.get('detalles'),
                'fecha_pactada': event.get('fecha_pactada'),
            })
        if new_vals:
            self.env['fastrak.tracking.event'].sudo().create(new_vals)
        # El estado final es el del evento más reciente.
        latest = None
        for event in events:
            raw = '%s %s' % (event.get('fecha') or '', event.get('hora') or '')
            parsed = None
            for fmt in ('%d/%m/%Y %H:%M', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M'):
                try:
                    parsed = datetime.strptime(raw.strip(), fmt)
                    break
                except ValueError:
                    continue
            if latest is None or (parsed and (latest[0] is None or parsed > latest[0])):
                latest = (parsed, event)
        if latest and latest[1]:
            new_state = fastrak_map_state(latest[1].get('estado'))
            if new_state != self.fastrak_state:
                self.fastrak_state = new_state
        self.fastrak_last_update = fields.Datetime.now()

    # ------------------------------------------------------------------
    # Acciones
    # ------------------------------------------------------------------

    def action_fastrak_generate_guide(self):
        """Genera la guía de despacho en Fastrak (POST /v2/guias)."""
        self.ensure_one()
        if self.fastrak_guia:
            raise UserError(_('Este albarán ya tiene una guía Fastrak: %s.') % self.fastrak_guia)
        if self.picking_type_id.code != 'outgoing':
            raise UserError(_('Solo se generan guías para albaranes de entrega.'))
        client = self._fastrak_client()
        payload = self._fastrak_prepare_guide_payload()
        response = client.call('v2/guias', payload)
        guia = response.get('guia')
        if not guia:
            raise UserError(_('Fastrak no devolvió un número de guía: %s') % response)
        self.write({
            'fastrak_guia': str(guia),
            'fastrak_state': 'creado',
            'fastrak_last_update': fields.Datetime.now(),
        })
        body = _('Guía Fastrak N° %s generada.') % guia
        if response.get('importe'):
            body += _(' Importe: %s.') % response['importe']
        self.message_post(body=body)
        return True

    def action_fastrak_print_label(self):
        """Descarga la etiqueta 10x15 en PDF (POST /v2/print-etiquetas-custom)."""
        self.ensure_one()
        if not self.fastrak_guia:
            raise UserError(_('Primero genere la guía Fastrak para este albarán.'))
        client = self._fastrak_client()
        response = client.call('v2/print-etiquetas-custom', {
            'nombre': FASTRAK_LABEL_TEMPLATE,
            'ides': [self.fastrak_guia],
            'tipo': 'fixed',
            'is_remito': False,
        })
        pdf_b64 = ''
        if isinstance(response, dict):
            pdf_b64 = (response.get('pdf_base64') or response.get('base64')
                       or response.get('pdf') or '')
        if not pdf_b64:
            raise UserError(_('Fastrak no devolvió la etiqueta en PDF: %s') % response)
        try:
            base64.b64decode(pdf_b64, validate=True)
        except Exception as exc:
            raise UserError(_('La etiqueta recibida no es un PDF válido.')) from exc
        if self.fastrak_label_attachment_id:
            self.fastrak_label_attachment_id.sudo().unlink()
        attachment = self.env['ir.attachment'].sudo().create({
            'name': 'Etiqueta Fastrak %s.pdf' % self.fastrak_guia,
            'datas': pdf_b64,
            'res_model': self._name,
            'res_id': self.id,
            'mimetype': 'application/pdf',
        })
        self.fastrak_label_attachment_id = attachment.id
        self.message_post(body=_('Etiqueta Fastrak generada para la guía %s.') % self.fastrak_guia,
                          attachment_ids=[attachment.id])
        return {
            'type': 'ir.actions.act_url',
            'url': '/web/content/%s?download=true' % attachment.id,
            'target': 'self',
        }

    def action_fastrak_update_tracking(self):
        """Consulta el estado del envío (POST /v2/seguimiento)."""
        self.ensure_one()
        if not self.fastrak_guia:
            raise UserError(_('Este albarán no tiene una guía Fastrak.'))
        client = self._fastrak_client()
        response = client.call('v2/seguimiento', {'nro_guia': int(self.fastrak_guia)})
        fechas = []
        if isinstance(response, dict):
            guia_data = response.get('guia') or {}
            fechas = guia_data.get('fechas') or []
        self._fastrak_register_events(fechas, source='api')
        return True

    def action_fastrak_view_events(self):
        """Muestra el historial completo de eventos de seguimiento."""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Fastrak: Historial de %s') % self.name,
            'res_model': 'fastrak.tracking.event',
            'view_mode': 'list,form',
            'domain': [('picking_id', '=', self.id)],
        }

    # ------------------------------------------------------------------
    # Validación automática y cron
    # ------------------------------------------------------------------

    def button_validate(self):
        res = super().button_validate()
        for picking in self:
            if isinstance(res, dict):  # un wizard abrió la validación: no generar aún
                continue
            company = picking._fastrak_company()
            if not company.fastrak_auto_generate or picking.fastrak_guia:
                continue
            if picking.picking_type_id.code != 'outgoing' or picking.state != 'done':
                continue
            try:
                picking.action_fastrak_generate_guide()
            except (UserError, FastrakApiError) as exc:
                _logger.warning('Fastrak: no se pudo generar la guía de %s: %s', picking.name, exc)
                picking.message_post(
                    body=_('No se pudo generar la guía Fastrak automáticamente: %s') % exc)
        return res

    @api.model
    def _cron_fastrak_update_tracking(self):
        """Actualiza periódicamente los envíos activos (no entregados ni con incidencia)."""
        pickings = self.search([
            ('fastrak_guia', '!=', False),
            ('fastrak_state', 'not in', FASTRAK_FINAL_STATES),
            ('picking_type_id.code', '=', 'outgoing'),
        ], order='fastrak_last_update asc', limit=100)
        for picking in pickings:
            try:
                picking.action_fastrak_update_tracking()
            except (UserError, FastrakApiError, ValueError) as exc:
                _logger.warning('Fastrak: no se pudo actualizar el tracking de %s: %s',
                                picking.name, exc)
        return True

    # ------------------------------------------------------------------
    # Webhook
    # ------------------------------------------------------------------

    @api.model
    def _fastrak_handle_webhook(self, data):
        """Procesa una notificación de cambio de estado enviada por FastTrack."""
        if not isinstance(data, dict):
            return {'processed': False, 'message': 'Formato no reconocido'}
        token = data.get('token')
        company = None
        if token:
            for candidate in self.env['res.company'].sudo().search(
                    [('fastrak_webhook_token', '!=', False)]):
                if candidate.fastrak_webhook_token_match(token):
                    company = candidate
                    break
        if not company:
            return {'processed': False, 'message': 'Token invalido'}
        guia = data.get('nro_guia') or data.get('guia') or ''
        picking = self.sudo().search([('fastrak_guia', '=', str(guia))], limit=1)
        if not picking:
            remito = data.get('remito')
            if remito:
                picking = self.sudo().search([
                    ('name', '=', remito),
                    ('picking_type_id.code', '=', 'outgoing'),
                ], limit=1)
        if not picking:
            return {'processed': False, 'message': 'Guia no encontrada'}
        state = fastrak_map_state(data.get('estado'))
        picking._fastrak_register_events([{
            'estado': data.get('estado'),
            'codigo_estado': data.get('codigo_estado'),
            'fecha': data.get('fecha') or fields.Date.today().strftime('%d/%m/%Y'),
            'hora': data.get('hora') or fields.Datetime.now().strftime('%H:%M'),
            'receptor': data.get('receptor'),
            'detalles': data.get('detalles') or data.get('message'),
        }], source='webhook')
        if state != picking.fastrak_state:
            picking.fastrak_state = state
        return {'processed': True, 'guia': picking.fastrak_guia}
