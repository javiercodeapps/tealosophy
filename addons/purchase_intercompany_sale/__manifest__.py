# -*- coding: utf-8 -*-
{
    "name": "Purchase Intercompany Sale",
    "summary": "Copia una OC confirmada a proveedor intercompañía como una OV en la compañía del proveedor",
    "description": """
Copia de orden de compra a orden de venta intercompañía
=======================================================
Permite, desde una orden de compra confirmada cuyo proveedor es otra
compañía de la base (identificada por CUIT/VAT), generar y confirmar una
orden de venta en la compañía del proveedor.

Reglas:
- Si el CUIT de la compañía de la OC es igual al CUIT de la compañía del
  proveedor, las líneas van con precio 0 y la OV no se puede facturar.
- Si el CUIT es distinto, las líneas copian el precio unitario de la OC.
""",
    "author": "Tealosophy",
    "license": "LGPL-3",
    "category": "Purchase",
    "version": "20.0.1.0.0",
    "depends": ["purchase", "sale_management"],
    "data": [
        "views/purchase_order_views.xml",
        "views/sale_order_views.xml",
    ],
    "installable": True,
}
