from datetime import date, timedelta

from odoo.tests import TransactionCase, tagged
from odoo.exceptions import ValidationError


@tagged('post_install', '-at_install')
class TestCarQuotation(TransactionCase):
    """報價單功能測試 — 對應 specs/features/sales/建立報價單.feature、利潤分析.feature、審核報價單.feature"""

    def setUp(self):
        super().setUp()
        self.currency = self.env['res.currency'].search([('name', '=', 'TWD')], limit=1)
        self.customer = self.env['res.partner'].create({'name': '張三'})
        self.salesperson = self.env['res.users'].create({
            'name': '王小明',
            'login': 'wang_quotation_test',
        })
        self.manager = self.env['res.users'].create({
            'name': '李經理',
            'login': 'li_manager_test',
        })
        self.vehicle_1 = self.env['car.vehicle'].create({
            'vin': 'VIN001234567Q',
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
        self.vehicle_2 = self.env['car.vehicle'].create({
            'vin': 'VIN001234568Q',
            'brand': 'Toyota',
            'model': 'RAV4 2.0',
            'year': 2025,
            'vehicle_type': 'new',
            'source': 'domestic',
            'status': 'in_stock',
            'cost': 920000,
            'list_price': 1080000,
            'currency_id': self.currency.id,
        })

    def _make_quotation(self, vehicle=None, sale_price=960000, state='draft'):
        if vehicle is None:
            vehicle = self.vehicle_1
        return self.env['car.quotation'].create({
            'vehicle_id': vehicle.id,
            'customer_id': self.customer.id,
            'salesperson_id': self.salesperson.id,
            'sale_price': sale_price,
            'currency_id': self.currency.id,
            'state': state,
        })

    # ── Rule: 序號自動產生 ────────────────────────────────

    def test_name_sequence_generated_on_create(self):
        """建立報價單後，name 應自動產生序號，不應仍為 'New'"""
        quotation = self._make_quotation()
        self.assertNotEqual(quotation.name, 'New', "name 不應保留預設值 'New'")
        self.assertTrue(quotation.name, "name 不應為空")

    # ── Rule: 業務員只能對在庫車輛建立報價單 ─────────────

    def test_create_quotation_success(self):
        """成功建立報價單，狀態為草稿"""
        quotation = self._make_quotation(sale_price=960000)
        self.assertTrue(quotation.exists())
        self.assertEqual(quotation.state, 'draft')
        self.assertEqual(quotation.vehicle_id, self.vehicle_1)
        self.assertEqual(quotation.customer_id, self.customer)

    # ── Rule: 系統自動計算毛利金額與毛利率 ──────────────

    def test_compute_cost_from_vehicle(self):
        """報價單成本應來自車輛成本"""
        quotation = self._make_quotation(sale_price=960000)
        self.assertEqual(quotation.cost, 850000)

    def test_compute_gross_profit(self):
        """毛利金額 = 售價 - 成本（960000 - 850000 = 110000）"""
        quotation = self._make_quotation(sale_price=960000)
        self.assertEqual(quotation.gross_profit, 110000)

    def test_compute_gross_margin(self):
        """毛利率 = 毛利金額 / 售價 × 100（110000 / 960000 ≈ 11.46%）"""
        quotation = self._make_quotation(sale_price=960000)
        self.assertAlmostEqual(quotation.gross_margin, 11.46, places=1)

    def test_compute_gross_margin_low(self):
        """低毛利率應正確計算（940000 - 920000 = 20000; 20000/940000 ≈ 2.13%）"""
        quotation = self._make_quotation(vehicle=self.vehicle_2, sale_price=940000)
        self.assertAlmostEqual(quotation.gross_margin, 2.13, places=1)

    def test_compute_is_below_threshold_false(self):
        """毛利率 11.46% 高於門檻 10%，is_below_threshold 應為 False"""
        quotation = self._make_quotation(sale_price=960000)
        self.assertFalse(quotation.is_below_threshold)

    def test_compute_is_below_threshold_true(self):
        """毛利率 2.13% 低於門檻 10%，is_below_threshold 應為 True"""
        quotation = self._make_quotation(vehicle=self.vehicle_2, sale_price=940000)
        self.assertTrue(quotation.is_below_threshold)

    # ── Rule: 報價單有效期限為 30 天 ──────────────────────

    def test_compute_expiry_date(self):
        """有效期限應為建立日期 + 30 天"""
        quotation = self._make_quotation()
        expected_expiry = date.today() + timedelta(days=30)
        self.assertEqual(quotation.expiry_date, expected_expiry)

    # ── Rule: 狀態流轉（submit/approve/reject）────────────

    def test_action_submit(self):
        """提交報價單後狀態應為「已提交」"""
        quotation = self._make_quotation()
        quotation.action_submit()
        self.assertEqual(quotation.state, 'submitted')

    def test_action_approve(self):
        """核准報價單後狀態應為「已核准」"""
        quotation = self._make_quotation(state='submitted')
        quotation.action_approve()
        self.assertEqual(quotation.state, 'approved')

    def test_action_reject(self):
        """退回報價單後狀態應為「已退回」"""
        quotation = self._make_quotation(state='submitted')
        quotation.action_reject()
        self.assertEqual(quotation.state, 'rejected')

    def test_action_convert_to_order(self):
        """已核准的報價單可轉為訂單，狀態應為「已轉訂單」"""
        quotation = self._make_quotation(state='approved')
        quotation.action_convert_to_order()
        self.assertEqual(quotation.state, 'converted')

    def test_used_vehicle_cost_from_purchase_cost(self):
        """二手車報價單的成本應來自 purchase_cost 欄位"""
        used_vehicle = self.env['car.vehicle'].create({
            'vin': 'USED_Q001',
            'brand': 'Honda',
            'model': 'CR-V',
            'year': 2020,
            'vehicle_type': 'used',
            'source': 'domestic',
            'status': 'in_stock',
            'cost': 300000,
            'purchase_cost': 280000,
            'currency_id': self.currency.id,
        })
        quotation = self._make_quotation(vehicle=used_vehicle, sale_price=380000)
        self.assertEqual(quotation.cost, 280000)
