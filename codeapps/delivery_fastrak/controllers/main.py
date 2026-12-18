from odoo import http
from odoo.http import request


class FastrakWebhookController(http.Controller):
    """Endpoint que recibe las notificaciones de cambio de estado de FastTrack.

    La URL se registra en Fastrak desde Ajustes > Fastrak > Registrar Webhook.
    Autenticación: el token secreto configurado en la compañía viaja en el
    payload y se valida contra ``res.company.fastrak_webhook_token``.
    """

    @http.route(
        '/fastrak/webhook', type='jsonrpc', auth='public', methods=['POST'],
        csrf=False, save_session=False)
    def fastrak_webhook(self, **kwargs):
        data = kwargs if kwargs else (request.jsonrequest or {})
        result = request.env['stock.picking'].sudo()._fastrak_handle_webhook(data)
        # FastTrack espera siempre HTTP 200 como confirmación.
        return {'status': 'ok', 'result': result}
