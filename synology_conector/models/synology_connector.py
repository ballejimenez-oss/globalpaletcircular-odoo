import logging
import base64
from requests.auth import HTTPBasicAuth
import requests
from odoo import models, fields, api, _
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)

class SynologyConnector(models.Model):
    _name = 'synology.connector'
    _description = 'Conexión a Synology NAS (WebDAV)'
    _order = 'name'

    name = fields.Char('Nombre', required=True)
    base_url = fields.Char('URL base (ej. https://nas.midominio:5006)', required=True)
    webdav_path = fields.Char('Ruta WebDAV (ej. /webdav/odoo_files/)', required=True)
    username = fields.Char('Usuario NAS', required=True)
    password = fields.Char('Contraseña NAS', required=True, repr=False)
    verify_ssl = fields.Boolean('Verificar SSL', default=True)
    active = fields.Boolean('Activo', default=True)

    nas_note = fields.Text('Nota', readonly=True)

    def _build_url(self, remote_path=''):
        self.ensure_one()
        base = self.base_url.rstrip('/')
        path = self.webdav_path.lstrip('/')
        if remote_path:
            return f"{base}/{path}/{remote_path.lstrip('/')}"
        return f"{base}/{path}/"

    def action_test_connection(self):
        """Prueba básica con PROPFIND (WebDAV). Mensaje en UI."""
        self.ensure_one()
        url = self._build_url()
        headers = {"Depth": "1"}
        try:
            res = requests.request('PROPFIND', url,
                                   auth=HTTPBasicAuth(self.username, self.password),
                                   headers=headers,
                                   verify=self.verify_ssl,
                                   timeout=15)
            if res.status_code in (200, 207):
                return {
                    'type': 'ir.actions.client',
                    'tag': 'display_notification',
                    'params': {
                        'title': _('Prueba de conexión NAS'),
                        'message': _('Conexión WebDAV exitosa: %s') % url,
                        'sticky': False,
                        'type': 'success',
                    },
                }
            else:
                _logger.warning('WebDAV test failed status %s: %s', res.status_code, res.text[:200])
                raise UserError(_('Error WebDAV: HTTP %s') % res.status_code)
        except Exception as e:
            _logger.exception('Error al probar conexión WebDAV')
            raise UserError(_('No se pudo conectar al NAS: %s') % str(e))

    def upload_file(self, remote_path, content_bytes):
        """Sube un archivo al NAS con método PUT (WebDAV)."""
        self.ensure_one()
        url = self._build_url(remote_path)
        try:
            res = requests.put(url, data=content_bytes,
                               auth=HTTPBasicAuth(self.username, self.password),
                               verify=self.verify_ssl,
                               timeout=60)
            if res.status_code not in (200, 201, 204):
                _logger.error('Upload failed: %s - %s', res.status_code, res.text[:200])
                raise UserError(_('Error al subir archivo. HTTP: %s') % res.status_code)
            return True
        except Exception as e:
            _logger.exception('Error upload_file')
            raise UserError(_('Error al subir archivo al NAS: %s') % str(e))

    def download_file(self, remote_path):
        """Descarga archivo desde NAS y devuelve bytes."""
        self.ensure_one()
        url = self._build_url(remote_path)
        try:
            res = requests.get(url,
                               auth=HTTPBasicAuth(self.username, self.password),
                               verify=self.verify_ssl,
                               timeout=60)
            if res.status_code == 200:
                return res.content
            raise UserError(_('Error al descargar archivo. HTTP: %s') % res.status_code)
        except Exception as e:
            _logger.exception('Error download_file')
            raise UserError(_('Error al descargar archivo del NAS: %s') % str(e))

    def list_folder_webdav(self, remote_folder=''):
        """Lista simple: intenta una PROPFIND y devuelve el XML bruto (usuario puede parsear)."""
        self.ensure_one()
        url = self._build_url(remote_folder)
        headers = {'Depth': '1'}
        try:
            res = requests.request('PROPFIND', url,
                                   auth=HTTPBasicAuth(self.username, self.password),
                                   headers=headers,
                                   verify=self.verify_ssl,
                                   timeout=20)
            if res.status_code in (200, 207):
                return res.text
            raise UserError(_('Error list folder. HTTP: %s') % res.status_code)
        except Exception as e:
            _logger.exception('Error list_folder_webdav')
            raise UserError(_('Error listando carpeta en NAS: %s') % str(e))
