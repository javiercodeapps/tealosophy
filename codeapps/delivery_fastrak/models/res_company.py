import hmac
import secrets

from odoo import fields, models

FASTRAK_WEBHOOK_ROUTE = '/fastrak/webhook'


class ResCompany(models.Model):
    _inherit = 'res.company'

    fastrak_environment = fields.Selection(
        [('sandbox', 'Sandbox'), ('prod', 'Producción')],
        string='Entorno Fastrak',
        default='prod',
        help='FastTrack habilita un ambiente por cliente con su propia URL y '
             'token (formato https://fasttrack.proteus.com.ar/api/{cliente}/tms). '
             'Las credenciales de Sandbox se solicitan aparte a FastTrack.',
    )
    fastrak_url_prod = fields.Char(
        string='URL Producción',
        default='https://fasttrack.proteus.com.ar/api/tealosophy/tms',
        help='URL de la API FastTrack TMS del ambiente de producción '
             '(formato https://fasttrack.proteus.com.ar/api/{cliente}/tms).',
    )
    fastrak_url_sandbox = fields.Char(
        string='URL Sandbox',
        help='URL del ambiente de pruebas, si FastTrack la habilita '
             '(se solicita aparte). Vacía mientras solo se opere en producción.',
    )
    fastrak_api_token = fields.Char(
        string='Token API Fastrak (Sandbox)',
        help='Token de acceso del ambiente de pruebas (access_token generado '
             'por FastTrack en /api/auth/login). Cada ambiente tiene su propio '
             'token: no reutilizar el de producción.',
    )
    fastrak_api_token_prod = fields.Char(
        string='Token API Fastrak (Producción)',
        copy=False,
        help='Token de acceso del ambiente de producción, que FastTrack '
             'entregará junto con la URL de producción al pasar a operar.',
    )
    fastrak_codigo_sucursal = fields.Char(
        string='Código de Sucursal',
        help='Código de sucursal asignado por FastTrack a esta cuenta '
             '(NO es el "9999" del ejemplo de la documentación: si no es el '
             'código correcto la API rechaza la guía con error 1703589167).',
    )
    fastrak_codigo_servicio = fields.Char(
        string='Código de Servicio',
        default='004',
        help='Servicio de entrega por defecto (ej.: 004 = STD). Consultable desde /v1/servicios.',
    )
    fastrak_tipo_operacion = fields.Char(
        string='Tipo de Operación',
        default='ENTREGA PAQUETERIA',
        help='ENTREGA, RETIRO, ENTREGA PAQUETERIA, etc.',
    )
    fastrak_pago_en = fields.Selection(
        [('ORIGEN', 'Origen'), ('DESTINO', 'Destino')],
        string='Pago en',
        default='ORIGEN',
    )
    fastrak_default_weight = fields.Float(
        string='Peso por Defecto (kg)',
        default=1.0,
        help='Peso usado cuando el albarán no tiene peso calculado.',
    )
    fastrak_default_value = fields.Float(
        string='Valor Declarado por Defecto',
        default=0.0,
    )
    fastrak_auto_generate = fields.Boolean(
        string='Generar Guía Automática al Validar',
        help='Genera la guía Fastrak automáticamente al validar el albarán de entrega '
             '(si no tiene una guía previa).',
    )
    fastrak_webhook_token = fields.Char(
        string='Token de Webhook',
        help='Token secreto que FastTrack reenviará en cada notificación para validar autenticidad.',
    )
    fastrak_webhook_usuario = fields.Char(
        string='Usuario de Webhook',
        help='Nombre de usuario / integrador registrado en el webhook de FastTrack.',
    )
    fastrak_webhook_sucursal = fields.Char(
        string='Sucursal de Webhook',
        help='Código de sucursal asociada al webhook (si se deja vacío se usa la sucursal general).',
    )

    def fastrak_client(self):
        """Devuelve un cliente HTTP configurado para el entorno activo."""
        self.ensure_one()
        from .fastrak_client import FastrakClient
        if self.fastrak_environment == 'prod':
            url = self.fastrak_url_prod
            token = self.fastrak_api_token_prod
        else:
            url = self.fastrak_url_sandbox
            token = self.fastrak_api_token
        return FastrakClient(url, token)

    def fastrak_webhook_url(self):
        """URL absoluta del endpoint que recibe los callbacks de FastTrack."""
        self.ensure_one()
        base_url = self.env['ir.config_parameter'].sudo().get_param('web.base.url')
        return base_url.rstrip('/') + FASTRAK_WEBHOOK_ROUTE

    def _fastrak_generate_webhook_token(self):
        return secrets.token_urlsafe(24)

    def fastrak_webhook_token_match(self, token):
        """True si ``token`` coincide (comparación a prueba de timing) con el token del webhook."""
        self.ensure_one()
        if not self.fastrak_webhook_token or token is None:
            return False
        return hmac.compare_digest(self.fastrak_webhook_token, str(token))
