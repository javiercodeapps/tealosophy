{
    'name': 'MRP: Requiere Reserva de Componentes',
    'version': '20.0.1.0.0',
    'category': 'Manufacturing/Manufacturing',
    'summary': 'Bloquea la validación de órdenes de producción si los componentes no están reservados',
    'description': """
Impide finalizar una orden de fabricación cuando algún componente no tiene stock
reservado en la ubicación de abastecimiento (ej.: componentes pendientes de
llegar por transferencia interna WH/Stock Planta → WH/Produccion).
""",
    'author': 'Tealosophy',
    'website': 'https://www.tealosophy.com',
    'license': 'LGPL-3',
    'depends': ['mrp'],
    'data': [],
    'installable': True,
    'application': False,
}
