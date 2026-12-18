# -*- coding: utf-8 -*-
{
    'name': 'Purchase: % Entrega a Tiempo cacheado',
    'version': '16.0.1.0.0',
    'summary': 'Guarda on_time_rate en la base y lo refresca con un cron diario',
    'description': """
El campo on_time_rate ("%% Entrega a Tiempo") de res.partner se recalcula en
cada lectura con una búsqueda sobre el historial de purchase.order.line y
stock.move. Con proveedores de mucho historial (ej. 135k líneas) esto
enlentece la apertura de cada orden de compra en ~5 segundos.

Este módulo:

* Convierte on_time_rate en campo almacenado (se lee de la base, no se
  recalcula al abrir la OC).
* Quita la dependencia automática de compra_line_ids: el valor ya no se
  recalcula al confirmar OCs ni al validar recepciones (eso también
  penalizaría la confirmación).
* Agrega un cron diario que refresca el valor de los proveedores con
  historial de compras, en lotes con commit por lote.
""",
    'author': 'Tealosophy',
    'website': 'https://www.tealosophy.com',
    'license': 'LGPL-3',
    'category': 'Inventory/Purchase',
    'depends': ['purchase_stock'],
    'data': [
        'data/ir_cron.xml',
    ],
    'installable': True,
    'application': False,
}
