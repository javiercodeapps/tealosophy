import requests

from odoo.tools.translate import _

FASTRAK_TIMEOUT = 60


class FastrakApiError(Exception):
    """Error en una llamada a la API de FastTrack TMS."""


class FastrakClient:
    """Cliente HTTP mínimo para la API FastTrack TMS (tms-openapi.json).

    Todos los endpoints son POST con autenticación
    ``Authorization: Bearer {access_token}`` y payload JSON.
    """

    def __init__(self, base_url, token, timeout=FASTRAK_TIMEOUT):
        self.base_url = (base_url or '').rstrip('/')
        self.token = token
        self.timeout = timeout

    def call(self, endpoint, payload=None):
        if not self.base_url:
            raise FastrakApiError(_('No hay URL de la API de Fastrak configurada.'))
        if not self.token:
            raise FastrakApiError(_('No hay token de la API de Fastrak configurado.'))
        url = '%s/%s' % (self.base_url, endpoint.lstrip('/'))
        try:
            response = requests.post(
                url,
                json=payload or {},
                headers={
                    'Authorization': 'Bearer %s' % self.token,
                    'Content-Type': 'application/json',
                },
                timeout=self.timeout,
            )
        except requests.RequestException as exc:
            raise FastrakApiError(_('Error de conexión con Fastrak: %s') % exc) from exc
        return self._handle_response(response, url)

    @staticmethod
    def _handle_response(response, url):
        try:
            data = response.json()
        except ValueError:
            data = None
        if not response.ok:
            message = response.reason or ''
            if isinstance(data, dict):
                message = data.get('message') or data.get('error') or message
            raise FastrakApiError(
                _('Fastrak respondió error %s en %s: %s') % (response.status_code, url, message)
            )
        if isinstance(data, dict) and str(data.get('status', '')).lower() in ('error', 'failed'):
            raise FastrakApiError(data.get('message') or _('Fastrak respondió con estado de error.'))
        if isinstance(data, dict) and data.get('success') is False:
            raise FastrakApiError(data.get('message') or _('Fastrak respondió con un error.'))
        return data
