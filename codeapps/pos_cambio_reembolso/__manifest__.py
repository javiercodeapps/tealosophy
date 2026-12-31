{
    'name': 'POS Cambio / Reembolso',
    'version': '20.0.1.0.0',
    'category': 'Point of Sale',
    'author': 'CodeApps SA',
    'summary': 'Circuito devolución/cambio: el monto entrado en CAMBIO/REEMBOLSO queda precargado en la venta siguiente',
    'description': """
POS Cambio / Reembolso
======================

Circuito para devoluciones / cambios:

1. Se registra la devolución y se cobra con el método de pago
   "CAMBIO / REEMBOLSO" (ingreso del dinero de la NC).
2. Al terminar esa venta, el monto ingresado por ese método queda como
   pendiente en la sesión.
3. En la venta siguiente, al abrir la pantalla de pago, se agrega
   automáticamente una línea de pago del método CAMBIO / REEMBOLSO por el
   monto pendiente (limitado al monto a pagar de la venta), lista para
   validar o ajustar.

Detalles:

* El método de pago se reconoce por nombre: si el nombre contiene
  "cambio" o "reembolso" (sin distinguir mayúsculas ni acentos).
* Si entran varias devoluciones seguidas, los montos se acumulan.
* Al validar la venta que usa el método, se descuenta del pendiente: si
  se usa de más, el resto queda disponible para la venta siguiente.
* El pendiente se limpia solo cuando se usa por completo; el cajero puede
  borrar la línea precargada si la venta no es un cambio.
""",
    'depends': ['point_of_sale'],
    'data': [],
    'assets': {
        'point_of_sale._assets_pos': [
            'pos_cambio_reembolso/static/src/js/pos_store.js',
            'pos_cambio_reembolso/static/src/js/payment_screen.js',
        ],
    },
    'installable': True,
    'license': 'LGPL-3',
}
