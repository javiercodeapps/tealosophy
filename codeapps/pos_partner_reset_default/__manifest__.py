{
    'name': 'POS Partner Reset Default',
    'version': '20.0.1.0.0',
    'category': 'Point of Sale',
    'author': 'CodeApps SA',
    'summary': 'Cada venta nueva del PoS arranca con el partner por defecto (Consumidor Final)',
    'description': """
POS Partner Reset Default
=========================

Asegura que cada venta nueva del Punto de Venta arranque con el partner por
defecto ("Consumidor Final" en Argentina, vía ``l10n_ar_pos``), sin arrastrar
el contacto de la venta anterior:

* ``createOrderIfNeeded``: si al crear un pedido no se pasa un contacto
  explícito, se asigna el partner por defecto (``getDefaultPartnerId``).
* ``getEmptyOrder``: al reutilizar un pedido vacío (fin de venta, pedido
  guardado, etc.) se le asigna el partner por defecto en lugar de dejarlo
  vacío o arrastrar un contacto previo.

Los flujos que pasan un contacto explícito (devoluciones, selección manual
del cliente, contacto recién creado) siguen funcionando igual.
""",
    'depends': ['point_of_sale', 'l10n_ar_pos'],
    'data': [],
    'assets': {
        'point_of_sale._assets_pos': [
            'pos_partner_reset_default/static/src/js/pos_store.js',
        ],
    },
    'installable': True,
    'license': 'LGPL-3',
}
