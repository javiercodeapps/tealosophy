{
    'name': 'POS Partner AFIP Update',
    'version': '20.0.1.0.0',
    'category': 'Point of Sale',
    'author': 'CodeApps SA',
    'summary': 'Botón "Update From ARCA" al crear/editar contactos en el PoS',
    'description': """
POS Partner AFIP Update
=======================

Agrega el botón "Update From ARCA" en el formulario de contacto que se abre
desde el Punto de Venta (creación/edición de contactos):

* Reutiliza la lógica de ``l10n_ar_edi_ux`` (``get_data_from_padron_afip``),
  sin abrir el asistente de actualización: consulta el padrón de ARCA y
  escribe directamente los datos (nombre, domicilio, responsabilidades, etc.).
* Al terminar, el diálogo se cierra y el PoS vuelve a leer el contacto
  actualizado y lo deja seleccionado en el pedido.
* Si el contacto no tiene CUIT cargado, pide cargarlo antes de consultar.
""",
    'depends': ['point_of_sale', 'l10n_ar_edi_ux'],
    'data': [],
    'assets': {
        'point_of_sale._assets_pos': [
            'pos_partner_afip_update/static/src/js/pos_store.js',
            'pos_partner_afip_update/static/src/js/form_controller.js',
            'pos_partner_afip_update/static/src/xml/partner_dialog_buttons.xml',
        ],
    },
    'installable': True,
    'license': 'LGPL-3',
}
