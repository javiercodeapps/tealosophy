# -*- coding: utf-8 -*-
{
    'name': 'OV: Estado Listo en Entregas, Producción y Preparación',
    'version': '20.0.1.0.0',
    'category': 'Sales/Sales',
    'summary': 'Estado Pendiente/Listo en los documentos derivados de una OV',
    'description': """
Agrega un estado a los documentos que se desprenden de una Orden de Venta:

* Documentos alcanzados: entregas y preparaciones (stock.picking) y órdenes
  de producción (mrp.production) generados por la OV.
* Estado por defecto: Pendiente.
* Pasa a Listo cuando la factura de la OV queda paga o cuando un usuario
  autoriza la preparación desde la propia Orden de Venta.
""",
    'author': 'Tealosophy',
    'website': 'https://www.tealosophy.com',
    'license': 'LGPL-3',
    'depends': ['sale_stock', 'sale_mrp', 'mrp'],
    'data': [
        'views/sale_order_views.xml',
        'views/stock_picking_views.xml',
        'views/mrp_production_views.xml',
    ],
    'installable': True,
    'application': False,
}
