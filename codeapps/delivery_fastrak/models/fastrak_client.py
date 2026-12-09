import logging

import requests

from odoo.tools.translate import _

_logger = logging.getLogger(__name__)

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
        _logger.debug('Fastrak POST %s payload=%s', url, payload)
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
            if data is None:
                message = response.text[:500]
                _logger.error(
                    'Fastrak %s %s -> %s', response.status_code, url, message)
            else:
                message = data.get('message') or ''
                details = data.get('details')
                if details:
                    # El wrapper de Fastrak esconde el error real en "details".
                    message = '%s | %s' % (message, details)
                if not message:
                    message = response.reason or 'error desconocido'
                _logger.error(
                    'Fastrak %s %s -> %s', response.status_code, url, data)
            raise FastrakApiError(
                _('Fastrak respondió error %s en %s: %s') % (response.status_code, url, message)
            )
        if isinstance(data, dict) and str(data.get('status', '')).lower() in ('error', 'failed'):
            raise FastrakApiError(data.get('message') or _('Fastrak respondió con estado de error.'))
        if isinstance(data, dict) and data.get('success') is False:
            raise FastrakApiError(data.get('message') or _('Fastrak respondió con un error.'))
        return data
