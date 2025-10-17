Synology Conector (Odoo 18)
==========================

Qué hace este módulo
- Permite configurar múltiples conexiones a Synology NAS (WebDAV).
- Test de conexión HTTPS (PROPFIND).
- Funciones para subir, descargar y listar (WebDAV).
- Preparado para ampliar con sincronización automática (cron jobs) y hooks sobre ir.attachment.

Seguridad
- Este módulo almacena las credenciales en campos del modelo. En la vista la contraseña aparece en campo enmascarado.
- Para mayor seguridad en producción recomendamos usar:
  * Certificados HTTPS válidos en el NAS y verificar SSL (verify_ssl True).
  * Usuarios NAS con permisos limitados a la carpeta compartida.
  * Guardar credenciales en un vault/secret manager si su proveedor lo permite y referenciarlas desde el módulo.
  * Si su hosting no permite módulos personalizados, migrar a Odoo.sh o servidor propio.

Instalación
1. Subir el ZIP del módulo desde Apps → Importar módulo (o desde Odoo.sh vía Git).
2. Reiniciar/Actualizar la lista de apps y luego instalar "Synology Conector".
3. Crear una nueva conexión: Configurar base_url (ej. https://mi-nas:5006), webdav_path (/webdav/odoo_files/), user y password.
4. Probar conexión.

Uso básico desde código (ejemplo):
```python
connector = env['synology.connector'].search([], limit=1)
connector.upload_file('folder/test.txt', b'Hola desde Odoo')
content = connector.download_file('folder/test.txt')
print(content)
```

Notas
- Este módulo usa la librería Python 'requests'. Asegúrese que su entorno de Odoo tiene 'requests' instalado.
  pip install requests
- En Odoo Cloud (odoo.com) suba el ZIP si su instancia permite importar módulos personalizados.
