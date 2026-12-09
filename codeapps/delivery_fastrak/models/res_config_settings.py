from odoo import _, fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    fastrak_environment = fields.Selection(
        related='company_id.fastrak_environment', readonly=False, string='Entorno Fastrak')
    fastrak_url_prod = fields.Char(
        related='company_id.fastrak_url_prod', readonly=False, string='URL Producción')
    fastrak_url_sandbox = fields.Char(
        related='company_id.fastrak_url_sandbox', readonly=False, string='URL Sandbox')
    fastrak_api_token = fields.Char(
        related='company_id.fastrak_api_token', readonly=False,
        string='Token API Fastrak (Sandbox)')
    fastrak_api_token_prod = fields.Char(
        related='company_id.fastrak_api_token_prod', readonly=False,
        string='Token API Fastrak (Producción)')
    fastrak_codigo_sucursal = fields.Char(
        related='company_id.fastrak_codigo_sucursal', readonly=False, string='Código de Sucursal')
    fastrak_codigo_servicio = fields.Char(
        related='company_id.fastrak_codigo_servicio', readonly=False, string='Código de Servicio')
    fastrak_tipo_operacion = fields.Char(
        related='company_id.fastrak_tipo_operacion', readonly=False, string='Tipo de Operación')
    fastrak_pago_en = fields.Selection(
        related='company_id.fastrak_pago_en', readonly=False, string='Pago en')
    fastrak_default_weight = fields.Float(
        related='company_id.fastrak_default_weight', readonly=False, string='Peso por Defecto (kg)')
    fastrak_default_value = fields.Float(
        related='company_id.fastrak_default_value', readonly=False, string='Valor Declarado por Defecto')
    fastrak_auto_generate = fields.Boolean(
        related='company_id.fastrak_auto_generate', readonly=False,
        string='Generar Guía Automática al Validar')
    fastrak_webhook_token = fields.Char(
        related='company_id.fastrak_webhook_token', readonly=False, string='Token de Webhook')
    fastrak_webhook_usuario = fields.Char(
        related='company_id.fastrak_webhook_usuario', readonly=False, string='Usuario de Webhook')
    fastrak_webhook_sucursal = fields.Char(
        related='company_id.fastrak_webhook_sucursal', readonly=False, string='Sucursal de Webhook')

    def action_fastrak_test_connection(self):
        """Prueba la conectividad contra /v2/provincias del entorno activo.

        Se usa el catálogo de provincias en lugar de dummy-test porque en
        algunas instalaciones de FastTrack ese endpoint no está habilitado.
        """
        self.ensure_one()
        try:
            client = self.company_id.fastrak_client()
            response = client.call('v2/provincias')
        except Exception as exc:
            message = str(exc)
            message_type = 'danger'
        else:
            count = len(response) if isinstance(response, list) else None
            if count:
                message = _(
                    'Conexión con Fastrak OK: token y URL válidos '
                    '(%s provincias en el catálogo).') % count
            else:
                message = _('Conexión con Fastrak OK: %s') % (response,)
            message_type = 'info'
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Fastrak'),
                'message': message,
                'type': message_type,
                'sticky': False,
            },
        }

    def action_fastrak_test_quote(self):
        """Prueba de integración completa contra /v2/cotizador.

        A diferencia de la guía, el cotizador no requiere código de sucursal,
        así que valida token, URL, servicio y composición de bultos sin crear
        ningún despacho. Requiere ``dimensiones`` en cada producto (el servidor
        lo exige aunque el spec lo marque opcional).
        """
        self.ensure_one()
        company = self.company_id
        payload = {
            'codigo_servicio': company.fastrak_codigo_servicio or '004',
            'cp_origen': '1870',
            'cp_destino': '1001',
            'valor_declarado': 0,
            'is_urgente': False,
            'productos': [{
                'bultos': 1,
                'peso': 1,
                'descripcion': 'Prueba de integracion Odoo',
                'dimensiones': {'alto': 10, 'largo': 10, 'profundidad': 10},
            }],
        }
        try:
            response = company.fastrak_client().call('v2/cotizador', payload)
        except Exception as exc:
            message = str(exc)
            message_type = 'danger'
        else:
            flete = response.get('importe_total_flete')
            message = _(
                'Cotización OK: servicio %s, flete total %s (fecha pactada: %s).'
            ) % (payload['codigo_servicio'], flete,
                 response.get('fecha_pactada') or '-')
            message_type = 'info'
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Fastrak'),
                'message': message,
                'type': message_type,
                'sticky': False,
            },
        }

    def action_fastrak_register_webhook(self):
        """Registra el webhook de seguimiento en Fastrak (/v2/integracion)."""
        self.ensure_one()
        company = self.company_id
        if not company.fastrak_webhook_token:
            company.fastrak_webhook_token = company._fastrak_generate_webhook_token()
        sucursal = company.fastrak_webhook_sucursal or company.fastrak_codigo_sucursal
        if not sucursal:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Fastrak'),
                    'message': _('Configure primero el código de sucursal.'),
                    'type': 'danger',
                    'sticky': False,
                },
            }
        payload = {
            'url': company.fastrak_webhook_url(),
            'notificacion': True,
            'token': company.fastrak_webhook_token,
            'usuario': company.fastrak_webhook_usuario or 'Odoo',
            'sucursal': sucursal,
        }
        try:
            company.fastrak_client().call('v2/integracion', payload)
        except Exception as exc:
            message = str(exc)
            message_type = 'danger'
        else:
            message = _('Webhook registrado en Fastrak: %s') % payload['url']
            message_type = 'info'
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Fastrak'),
                'message': message,
                'type': message_type,
                'sticky': False,
            },
        }
