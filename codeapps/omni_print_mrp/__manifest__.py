# -*- coding: utf-8 -*-
{
    'name': 'Omni Print MRP: Balanza en Órdenes de Trabajo',
    'version': '20.0.1.0.0',
    'summary': 'Escanear componente y pesar en la balanza para registrar el consumo en órdenes de producción',
    'description': """
Wizard de escaneo + pesaje para la fabricación:

* Botón en la orden de trabajo y en la orden de producción.
* Escaneo del código de barras del componente (o referencia interna).
* Lectura del peso desde la balanza vía el agente local de Omni Print
  (GET http://127.0.0.1:32276/scale/weight).
* El peso leído define la cantidad consumida del componente
  (reemplazar o sumar al consumo registrado).
""",
    'author': 'Tealosophy',
    'website': 'https://www.tealosophy.com',
    'license': 'LGPL-3',
    'category': 'Manufacturing/Manufacturing',
    'depends': ['mrp'],
    'data': [
        'security/ir.access.csv',
        'views/omni_scale_wizard_views.xml',
        'views/mrp_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'omni_print_mrp/static/src/omni_scale_widget.js',
            'omni_print_mrp/static/src/omni_scale_widget.xml',
        ],
    },
    'installable': True,
    'application': False,
}
