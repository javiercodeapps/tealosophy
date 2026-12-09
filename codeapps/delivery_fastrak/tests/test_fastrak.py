from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestFastrakCommon(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.company.write({
            'fastrak_api_token': 'test-token',
            'fastrak_codigo_sucursal': '9999',
            'fastrak_url_sandbox': 'https://sandbox.example/tms',
            'fastrak_environment': 'sandbox',
        })
        cls.partner = cls.env['res.partner'].create({
            'name': 'Cristian Escudero',
            'street': 'Mariano Ferreyra 1302',
            'city': 'Avellaneda',
            'zip': '1870',
            'phone': '+5491111111111',
        })
        cls.picking_type = cls.env['stock.picking.type'].search([
            ('code', '=', 'outgoing'),
            ('company_id', 'in', (cls.company | cls.env.ref('base.main_company')).ids),
        ], limit=1)
        cls.picking = cls.env['stock.picking'].create({
            'picking_type_id': cls.picking_type.id,
            'location_id': cls.picking_type.default_location_src_id.id
            or cls.env.ref('stock.stock_location_stock').id,
            'location_dest_id': cls.picking_type.default_location_dest_id.id
            or cls.env.ref('stock.stock_location_customers').id,
            'partner_id': cls.partner.id,
            'company_id': cls.company.id,
        })

    def test_map_state(self):
        from odoo.addons.delivery_fastrak.models.stock_picking import fastrak_map_state
        self.assertEqual(fastrak_map_state('Solicitud Confirmada'), 'creado')
        self.assertEqual(fastrak_map_state('En Tránsito'), 'en_transito')
        self.assertEqual(fastrak_map_state('En Reparto'), 'en_reparto')
        self.assertEqual(fastrak_map_state('Entregado'), 'entregado')
        self.assertEqual(fastrak_map_state('POD'), 'entregado')
        self.assertEqual(fastrak_map_state('Cancelado'), 'incidencia')
        self.assertEqual(fastrak_map_state('Con Demora'), 'incidencia')
        self.assertEqual(fastrak_map_state('Estado Rarísimo'), 'en_proceso')
        self.assertEqual(fastrak_map_state(None), 'en_proceso')

    def test_map_provincia(self):
        from odoo.addons.delivery_fastrak.models.stock_picking import fastrak_map_provincia
        provincias = self.env['res.country.state'].search([
            ('country_id', '=', self.env.ref('base.ar').id)])
        buenos_aires = provincias.filtered(
            lambda s: s.code == 'AR-B') or provincias[:1]
        caba = provincias.filtered(lambda s: s.code == 'AR-C')
        # El catálogo de Fastrak es sin acentos y CABA se escribe "C.A.B.A.".
        self.assertEqual(fastrak_map_provincia(buenos_aires), 'BUENOS AIRES')
        self.assertEqual(fastrak_map_provincia(caba), 'C.A.B.A.')
        self.assertEqual(fastrak_map_provincia(None), '')
        # Toda provincia de Odoo debe mapear a un nombre del catálogo real.
        catalogo = {
            'C.A.B.A.', 'BUENOS AIRES', 'CATAMARCA', 'CORDOBA', 'CORRIENTES',
            'CHACO', 'CHUBUT', 'ENTRE RIOS', 'FORMOSA', 'JUJUY', 'LA PAMPA',
            'LA RIOJA', 'MENDOZA', 'MISIONES', 'NEUQUEN', 'RIO NEGRO',
            'SALTA', 'SAN JUAN', 'SAN LUIS', 'SANTA CRUZ', 'SANTA FE',
            'SANTIAGO DEL ESTERO', 'TUCUMAN', 'TIERRA DEL FUEGO'}
        for state in provincias:
            self.assertIn(fastrak_map_provincia(state), catalogo)

    def test_split_street(self):
        from odoo.addons.delivery_fastrak.models.stock_picking import fastrak_split_street
        self.assertEqual(fastrak_split_street('Mariano Ferreyra 1302'), ('Mariano Ferreyra', '1302'))
        self.assertEqual(fastrak_split_street('Av. Siempre Viva 742 B'), ('Av. Siempre Viva', '742B'))
        self.assertEqual(fastrak_split_street('Calle sin altura'), ('Calle sin altura', 'S/N'))
        self.assertEqual(fastrak_split_street(''), ('', ''))

    def test_prepare_guide_payload(self):
        self.picking.fastrak_fragil = True
        self.picking.fastrak_valor_declarado = 1000
        payload = self.picking._fastrak_prepare_guide_payload()
        self.assertEqual(payload['codigo_sucursal'], '9999')
        self.assertEqual(payload['fragil'], True)
        self.assertEqual(payload['valor_declarado'], 1000)
        self.assertEqual(payload['remito'], self.picking.name)
        comprador = payload['comprador']
        self.assertEqual(comprador['destinatario'], 'Cristian Escudero')
        self.assertEqual(comprador['calle'], 'Mariano Ferreyra')
        self.assertEqual(comprador['altura'], '1302')
        self.assertEqual(comprador['localidad'], 'Avellaneda')
        self.assertEqual(comprador['cp'], '1870')
        self.assertEqual(comprador['celular'], '+5491111111111')
        self.assertEqual(payload['productos'][0]['peso'], 1)  # default weight
        self.assertEqual(payload['productos'][0]['bultos'], 1)

    def test_missing_data_blocks_generation(self):
        from odoo.exceptions import UserError
        partner = self.env['res.partner'].create({'name': 'Cliente Incompleto'})
        picking = self.env['stock.picking'].create({
            'picking_type_id': self.picking_type.id,
            'location_id': self.picking.location_id.id,
            'location_dest_id': self.picking.location_dest_id.id,
            'partner_id': partner.id,
            'company_id': self.company.id,
        })
        missing = picking._fastrak_get_missing_data()
        self.assertIn('Calle y altura de la dirección', missing)
        self.assertIn('Localidad', missing)
        self.assertIn('Provincia', missing)
        self.assertIn('Código postal', missing)
        self.assertTrue(picking.fastrak_missing_data)
        with self.assertRaises(UserError):
            picking._fastrak_prepare_guide_payload()

    def test_register_events_updates_state(self):
        self.picking.fastrak_guia = '101851884'
        self.picking.fastrak_state = 'creado'
        self.picking._fastrak_register_events([
            {
                'fecha': '01/09/2022', 'hora': '15:25',
                'estado': 'Solicitud Confirmada', 'codigo_estado': 41,
            },
            {
                'fecha': '02/09/2022', 'hora': '10:00',
                'estado': 'En Tránsito', 'codigo_estado': 42,
            },
        ])
        self.assertEqual(self.picking.fastrak_state, 'en_transito')
        self.assertEqual(len(self.picking.fastrak_event_ids), 2)
        self.assertTrue(self.picking.fastrak_last_update)
        # No duplica eventos
        self.picking._fastrak_register_events([
            {
                'fecha': '02/09/2022', 'hora': '10:00',
                'estado': 'En Tránsito', 'codigo_estado': 42,
            },
        ])
        self.assertEqual(len(self.picking.fastrak_event_ids), 2)

    def test_webhook_token_and_handling(self):
        self.company.fastrak_webhook_token = 'secreto123'
        self.picking.fastrak_guia = '101851884'
        result = self.env['stock.picking']._fastrak_handle_webhook({
            'token': 'secreto123',
            'nro_guia': '101851884',
            'estado': 'Entregado',
            'fecha': '03/09/2022',
            'hora': '12:54',
            'receptor': 'Martin Gattelet',
        })
        self.assertTrue(result['processed'])
        self.assertEqual(self.picking.fastrak_state, 'entregado')
        event = self.picking.fastrak_event_ids[0]
        self.assertEqual(event.source, 'webhook')
        self.assertEqual(event.receptor, 'Martin Gattelet')
        # Token inválido
        result = self.env['stock.picking']._fastrak_handle_webhook({
            'token': 'otro', 'nro_guia': '101851884', 'estado': 'Entregado'})
        self.assertFalse(result['processed'])
