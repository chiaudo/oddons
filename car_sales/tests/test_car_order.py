from odoo.tests import TransactionCase, tagged
from odoo.exceptions import ValidationError


@tagged('post_install', '-at_install')
class TestCarOrder(TransactionCase):
    """銷售訂單功能測試 — 對應 specs/features/sales/建立銷售訂單.feature"""

    def setUp(self):
        super().setUp()
        self.currency = self.env['res.currency'].search([('name', '=', 'TWD')], limit=1)
        self.customer = self.env['res.partner'].create({'name': '張三'})
        self.salesperson = self.env['res.users'].create({
            'name': '王小明',
            'login': 'wang_order_test',
        })
        self.vehicle = self.env['car.vehicle'].create({
            'vin': 'VIN001234567O',
            'brand': 'Toyota',
            'model': 'Camry 2.5',
            'year': 2025,
            'vehicle_type': 'new',
            'source': 'domestic',
            'status': 'in_stock',
            'cost': 850000,
            'list_price': 980000,
            'currency_id': self.currency.id,
        })
        # Create quotation in approved state
        self.quotation = self.env['car.quotation'].create({
            'vehicle_id': self.vehicle.id,
            'customer_id': self.customer.id,
            'salesperson_id': self.salesperson.id,
            'sale_price': 960000,
            'currency_id': self.currency.id,
            'state': 'approved',
        })

    # ── Rule: 序號自動產生 ────────────────────────────────

    def test_name_sequence_generated_on_create(self):
        """建立訂單後，name 應自動產生序號，不應仍為 'New'"""
        order = self.env['car.order'].create({
            'quotation_id': self.quotation.id,
            'vehicle_id': self.vehicle.id,
            'customer_id': self.customer.id,
            'salesperson_id': self.salesperson.id,
            'sale_price': 960000,
            'currency_id': self.currency.id,
        })
        self.assertNotEqual(order.name, 'New')
        self.assertTrue(order.name)

    # ── Rule: 核准的報價單可轉換為銷售訂單 ───────────────

    def test_create_order_from_quotation(self):
        """報價單轉訂單後，訂單應建立且狀態為已確認"""
        self.quotation.action_convert_to_order()
        self.assertEqual(self.quotation.state, 'converted')
        self.assertTrue(self.quotation.order_id)
        order = self.quotation.order_id
        self.assertEqual(order.state, 'confirmed')

    def test_vehicle_reserved_after_order(self):
        """訂單建立後，車輛狀態應變為「已預訂」"""
        self.quotation.action_convert_to_order()
        self.assertEqual(self.vehicle.status, 'reserved')

    def test_order_stores_payment_method(self):
        """訂單應記錄付款方式"""
        order = self.env['car.order'].create({
            'quotation_id': self.quotation.id,
            'vehicle_id': self.vehicle.id,
            'customer_id': self.customer.id,
            'salesperson_id': self.salesperson.id,
            'sale_price': 960000,
            'currency_id': self.currency.id,
            'payment_method': 'loan',
        })
        self.assertEqual(order.payment_method, 'loan')

    def test_order_default_state_is_confirmed(self):
        """訂單預設狀態應為「已確認」"""
        order = self.env['car.order'].create({
            'vehicle_id': self.vehicle.id,
            'customer_id': self.customer.id,
            'salesperson_id': self.salesperson.id,
            'sale_price': 960000,
            'currency_id': self.currency.id,
        })
        self.assertEqual(order.state, 'confirmed')
