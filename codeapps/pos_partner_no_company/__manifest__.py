{
    'name': 'POS Partner No Company',
    'version': '20.0.1.0.0',
    'category': 'Point of Sale',
    'author': 'CodeApps SA',
    'summary': 'Los contactos creados desde el PoS quedan sin empresa, compartidos entre compañías',
    'description': """
POS Partner No Company
======================

Al crear un contacto desde el Punto de Venta, el registro termina asociado a
la empresa de la sesión, lo que impide seleccionarlo en las demás compañías.

Este módulo fuerza ``default_company_id = False`` en la acción del formulario
de contacto que abre el PoS (``action_open_partner_view``), de modo que el
contacto se crea con el campo "Empresa" vacío y queda disponible para todas
las empresas.

Nota: si el contacto se crea como hijo de otra empresa (campo "Empleador"),
sí hereda la empresa del padre, como en el resto de Odoo.
""",
    'depends': ['point_of_sale'],
    'data': [],
    'installable': True,
    'license': 'LGPL-3',
}
