{
    "name": "Synology Conector",
    "summary": "Conector Odoo ↔ Synology NAS (WebDAV). Preparado para sincronización.",
    "version": "18.0.1.0.0",
    "author": "GPC",
    "license": "LGPL-3",
    "depends": ["base", "documents"],
    "data": [
        "security/ir.model.access.csv",
        "views/synology_views.xml"
    ],
    "installable": true,
    "application": false
}
