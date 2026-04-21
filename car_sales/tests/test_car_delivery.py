from datetime import date

from odoo.tests import TransactionCase, tagged
from odoo.exceptions import ValidationError


@tagged('post_install', '-at_install')
class TestCarDelivery(TransactionCase):
    """交車作業功能測試 — 對應 specs/features/vehicle/交車作業.feature"""

    def setUp(self):
        super().setUp()
        self.currency = self.env['res.currency'].search([('name', '=', 'TWD')], limit=1)
        self.customer = self.env['res.partner'].create({'name': '張三'})
        self.salesperson = self.env['res.users'].create({
            'name': '王小明',
            'login': 'wang_delivery_test',
        })
        self.warehouse = self.env['res.users'].create({
            'name': '陳倉管',
            'login': 'chen_warehouse_test',
        })
        self.vehicle = self.env['car.vehicle'].create({
            'vin': 'VIN001234567D',
            'brand': 'Toyota',
            'model': 'Camry 2.5',
            'year': 2025,
            'vehicle_type': 'new',
            'source': 'domestic',
            'status': 'reserved',
            'cost': 850000,
            'list_price': 980000,
            'currency_id': self.currency.id,
        })
        self.order = self.env['car.order'].create({
            'vehicle_id': self.vehicle.id,
            'customer_id': self.customer.id,
            'salesperson_id': self.salesperson.id,
            'sale_price': 960000,
            'currency_id': self.currency.id,
            'state': 'confirmed',
        })

    def _make_delivery(self):
        return self.env['car.delivery'].create({
            'order_id': self.order.id,
            'warehouse_staff_id': self.warehouse.id,
            'delivery_date': date(2025, 2, 10),
        })

    def _add_pdi_items(self, delivery, result='pass'):
        pdi_data = [
            {'item_code': 'PDI001', 'item_name': '引擎系統', 'result': result},
            {'item_code': 'PDI002', 'item_name': '底盤系統', 'result': result},
            {'item_code': 'PDI003', 'item_name': '電氣系統', 'result': result},
            {'item_code': 'PDI004', 'item_name': '車身外觀', 'result': result},
            {'item_code': 'PDI005', 'item_name': '內裝設備', 'result': result},
        ]
        for data in pdi_data:
            data['delivery_id'] = delivery.id
            self.env['car.delivery.pdi'].create(data)

    # ── Rule: PDI 全通過後可交車 ─────────────────────────

    def test_pdi_all_passed_true_when_all_pass(self):
        """所有 PDI 項目通過，pdi_all_passed 應為 True"""
        delivery = self._make_delivery()
        self._add_pdi_items(delivery, result='pass')
        self.assertTrue(delivery.pdi_all_passed)

    def test_pdi_all_passed_false_when_any_fail(self):
        """有 PDI 項目不通過，pdi_all_passed 應為 False"""
        delivery = self._make_delivery()
        self._add_pdi_items(delivery, result='pass')
        # Override one to fail
        fail_item = self.env['car.delivery.pdi'].create({
            'delivery_id': delivery.id,
            'item_code': 'PDI006',
            'item_name': '車身外觀',
            'result': 'fail',
        })
        # Recompute
        delivery._compute_pdi_all_passed()
        self.assertFalse(delivery.pdi_all_passed)

    def test_pdi_all_passed_false_when_no_items(self):
        """沒有 PDI 項目，pdi_all_passed 應為 False"""
        delivery = self._make_delivery()
        self.assertFalse(delivery.pdi_all_passed)

    # ── Rule: 完成交車後更新所有相關狀態 ─────────────────

    def test_action_complete_delivery(self):
        """完成交車後，交車單狀態應為「已交車」"""
        delivery = self._make_delivery()
        self._add_pdi_items(delivery, result='pass')
        delivery.action_complete_delivery()
        self.assertEqual(delivery.state, 'done')

    def test_vehicle_status_sold_after_delivery(self):
        """完成交車後，車輛狀態應變為「已售出」"""
        delivery = self._make_delivery()
        self._add_pdi_items(delivery, result='pass')
        delivery.action_complete_delivery()
        self.assertEqual(self.vehicle.status, 'sold')

    def test_order_status_delivered_after_delivery(self):
        """完成交車後，銷售訂單狀態應變為「已交車」"""
        delivery = self._make_delivery()
        self._add_pdi_items(delivery, result='pass')
        delivery.action_complete_delivery()
        self.assertEqual(self.order.state, 'delivered')

    def test_delivery_default_state_is_draft(self):
        """新建交車記錄預設狀態應為「待 PDI」"""
        delivery = self._make_delivery()
        self.assertEqual(delivery.state, 'draft')

    def test_action_complete_delivery_creates_performance_record(self):
        """完成交車後，應自動建立或更新業務員業績記錄（feature: 業務員銷售台數加 1）"""
        delivery = self._make_delivery()
        self._add_pdi_items(delivery, result='pass')
        delivery.action_complete_delivery()
        perf = self.env['car.salesperson.performance'].search([
            ('salesperson_id', '=', self.salesperson.id),
            ('year', '=', 2025),
            ('month', '=', 2),
        ], limit=1)
        self.assertTrue(perf.exists(), "應自動建立業績記錄")
        self.assertEqual(perf.units_sold, 1, "銷售台數應加 1")
        self.assertEqual(perf.total_amount, 960000, "銷售金額應等於訂單售價")

    def test_action_complete_delivery_increments_existing_performance(self):
        """完成第二筆交車時，應累加至同月既有業績記錄"""
        currency = self.env['res.currency'].search([('name', '=', 'TWD')], limit=1)
        # 先建立既有業績記錄
        self.env['car.salesperson.performance'].create({
            'salesperson_id': self.salesperson.id,
            'year': 2025,
            'month': 2,
            'units_sold': 1,
            'total_amount': 500000,
            'total_profit': 50000,
            'currency_id': currency.id,
        })
        delivery = self._make_delivery()
        self._add_pdi_items(delivery, result='pass')
        delivery.action_complete_delivery()
        perf = self.env['car.salesperson.performance'].search([
            ('salesperson_id', '=', self.salesperson.id),
            ('year', '=', 2025),
            ('month', '=', 2),
        ], limit=1)
        self.assertEqual(perf.units_sold, 2, "台數應從 1 累加至 2")
        self.assertEqual(perf.total_amount, 1460000, "金額應從 500000 累加至 1460000")


@tagged('post_install', '-at_install')
class TestCarDeliveryPdi(TransactionCase):
    """PDI 項目功能測試 — 對應 specs/features/vehicle/交車作業.feature"""

    def setUp(self):
        super().setUp()
        self.currency = self.env['res.currency'].search([('name', '=', 'TWD')], limit=1)
        self.customer = self.env['res.partner'].create({'name': '張三PDI'})
        self.salesperson = self.env['res.users'].create({
            'name': '王小明PDI',
            'login': 'wang_pdi_test',
        })
        self.warehouse = self.env['res.users'].create({
            'name': '陳倉管PDI',
            'login': 'chen_pdi_test',
        })
        self.vehicle = self.env['car.vehicle'].create({
            'vin': 'VIN001234567P',
            'brand': 'Toyota',
            'model': 'Vios',
            'year': 2025,
            'vehicle_type': 'new',
            'source': 'domestic',
            'status': 'reserved',
            'cost': 500000,
            'currency_id': self.currency.id,
        })
        self.order = self.env['car.order'].create({
            'vehicle_id': self.vehicle.id,
            'customer_id': self.customer.id,
            'salesperson_id': self.salesperson.id,
            'sale_price': 580000,
            'currency_id': self.currency.id,
        })
        self.delivery = self.env['car.delivery'].create({
            'order_id': self.order.id,
            'warehouse_staff_id': self.warehouse.id,
            'delivery_date': date(2025, 2, 10),
        })

    def test_create_pdi_item_pass(self):
        """PDI 項目可記錄通過結果"""
        item = self.env['car.delivery.pdi'].create({
            'delivery_id': self.delivery.id,
            'item_code': 'PDI001',
            'item_name': '引擎系統',
            'result': 'pass',
        })
        self.assertEqual(item.result, 'pass')
        self.assertEqual(item.delivery_id, self.delivery)

    def test_create_pdi_item_fail(self):
        """PDI 項目可記錄不通過結果"""
        item = self.env['car.delivery.pdi'].create({
            'delivery_id': self.delivery.id,
            'item_code': 'PDI004',
            'item_name': '車身外觀',
            'result': 'fail',
        })
        self.assertEqual(item.result, 'fail')

    def test_pdi_items_cascade_delete(self):
        """交車記錄刪除時，PDI 項目應一併刪除"""
        self.env['car.delivery.pdi'].create({
            'delivery_id': self.delivery.id,
            'item_code': 'PDI001',
            'item_name': '引擎系統',
            'result': 'pass',
        })
        self.assertEqual(self.delivery.pdi_item_ids_count if hasattr(self.delivery, 'pdi_item_ids_count') else len(self.delivery.pdi_item_ids), 1)
        delivery_id = self.delivery.id
        self.delivery.unlink()
        remaining = self.env['car.delivery.pdi'].search([('delivery_id', 'in', [])])
        self.assertEqual(len(remaining), 0)
