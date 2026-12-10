# -*- coding: utf-8 -*-
{
    'name': 'Omni Print Stock: Balanza en Albaranes',
    'version': '20.0.1.0.0',
    'summary': 'Escanear producto y pesar en la balanza para registrar la cantidad en albaranes',
    'description': """
Wizard de escaneo + pesaje para los albaranes (stock.picking):

* Botón en el albarán.
* Escaneo del código de barras del producto (o referencia interna).
* Lectura del peso desde la balanza vía el agente local de Omni Print
  (GET http://127.0.0.1:32276/scale/weight).
* El peso leído define la cantidad realizada del move
  (reemplazar o sumar a la ya registrada).

Basado en omni_print_mrp (misma integración para fabricación).
""",
    'author': 'Tealosophy',
    'website': 'https://www.tealosophy.com',
    'license': 'LGPL-3',
    'category': 'Inventory/Inventory',
    'depends': ['stock'],
    'data': [
        'security/ir.access.csv',
        'views/omni_scale_wizard_views.xml',
        'views/stock_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'omni_print_stock/static/src/omni_scale_widget.js',
            'omni_print_stock/static/src/omni_scale_widget.xml',
        ],
    },
    'installable': True,
    'application': False,
}
