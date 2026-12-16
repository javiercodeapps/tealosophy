# -*- coding: utf-8 -*-
{
    'name': 'Intercompany Casa Matriz: OC Sucursal -> OV Matriz',
    'version': '20.0.1.0.0',
    'summary': 'Las sucursales compran a la casa matriz y la OC genera una OV confirmada en la matriz',
    'description': """
Flujo inter-compañía con casa matriz (Tealosophy) y sucursales:

* Checkbox "Casa matriz" en res.company: identifica a la matriz.
* En las sucursales el reabastecimiento desde la matriz es siempre por
  compra (ruta Buy con proveedor = partner de la matriz).
* Al confirmar una OC en la sucursal cuyo proveedor es el partner de la
  casa matriz, se genera y confirma automáticamente una Orden de Venta
  en la matriz (cliente = sucursal, cantidades y precios de la OC).
* Si la sucursal comparte CUIT con la matriz, la OV se genera con
  precio 0 en todas sus líneas (no hay venta real intra-grupo) y sus
  facturas usan el diario de ventas intercompany configurable en la
  compañía matriz (campo "Diario de ventas intercompany").
* Smart button en la OC para abrir la OV generada.
""",
    'author': 'Tealosophy',
    'website': 'https://www.tealosophy.com',
    'license': 'LGPL-3',
    'category': 'Sales/Sales',
    'depends': ['sale', 'purchase', 'stock'],
    'data': [
        'views/res_company_views.xml',
        'views/purchase_views.xml',
        'views/sale_views.xml',
    ],
    'installable': True,
    'application': False,
}
