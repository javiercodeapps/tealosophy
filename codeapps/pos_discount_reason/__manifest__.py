{
    'name': 'POS Discount Reason',
    'version': '20.0.1.1.0',
    'category': 'Point of Sale',
    'author': 'CodeApps SA',
    'summary': 'Solicita y guarda el motivo del descuento por línea en el Punto de Venta',
    'description': """
POS Discount Reason
===================

Permite configurar el Punto de Venta para:

* Solicitar un motivo (texto libre) al aplicar un descuento a una línea del pedido.
* Solicitar un motivo (texto libre) al aplicar un descuento global con el botón "Discount".
* Mostrar el motivo en la línea del pedido y guardarlo en el pedido del PoS.
* Restringir la validación del pago si alguna línea con descuento no tiene motivo.
* Mostrar un teclado virtual en el popup del motivo.
* Añadir la columna "Discount Reason" en el backend de pedidos del PoS.
""",
    'depends': ['point_of_sale', 'pos_discount'],
    'data': [
        'views/pos_order_views.xml',
        'views/res_config_settings_views.xml',
    ],
    'assets': {
        'point_of_sale._assets_pos': [
            'pos_discount_reason/static/src/scss/discount_reason.scss',
            'pos_discount_reason/static/src/js/discount_reason_popup.js',
            'pos_discount_reason/static/src/js/pos_store.js',
            'pos_discount_reason/static/src/js/discount_reason_global.js',
            'pos_discount_reason/static/src/js/order_payment_validation.js',
            'pos_discount_reason/static/src/js/orderline.js',
            'pos_discount_reason/static/src/xml/discount_reason_popup.xml',
            'pos_discount_reason/static/src/xml/orderline.xml',
        ],
    },
    'installable': True,
    'license': 'LGPL-3',
}
