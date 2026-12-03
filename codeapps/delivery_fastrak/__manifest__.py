{
    'name': 'Fastrak (Despachos)',
    'version': '20.0.1.0.0',
    'category': 'Inventory/Delivery',
    'summary': 'Integración con FastTrack TMS: guías de despacho, etiquetas 10x15 y seguimiento de envíos',
    'description': """
Integración logística con FastTrack TMS (Proteus) desde los albaranes de entrega:

* Generación de guía de despacho (botón manual, opcionalmente automática al validar).
* Impresión de etiquetas oficiales 10x15 cm en PDF, adjuntas al albarán.
* Seguimiento del estado del envío (API + webhook) con historial de eventos.
* Configuración de credenciales, sucursal, servicio y entorno (sandbox/producción).
""",
    'author': 'Tealosophy',
    'website': 'https://www.tealosophy.com',
    'license': 'LGPL-3',
    'depends': ['stock', 'mail'],
    'data': [
        'security/ir.model.access.csv',
        'data/ir_cron_data.xml',
        'views/res_config_settings_views.xml',
        'views/stock_picking_views.xml',
    ],
    'installable': True,
    'application': False,
}
