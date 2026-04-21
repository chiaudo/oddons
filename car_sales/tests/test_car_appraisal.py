from datetime import date

from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestCarAppraisal(TransactionCase):
    """二手車評估報告功能測試 — 對應 specs/features/used_car/二手車管理.feature"""

    def setUp(self):
        super().setUp()
        self.appraiser = self.env['res.users'].create({
            'name': '林評估',
            'login': 'lin_appraiser_test',
        })
        self.currency = self.env['res.currency'].search([('name', '=', 'TWD')], limit=1)
        self.vehicle = self.env['car.vehicle'].create({
            'vin': 'USED001234EVL',
            'brand': 'Honda',
            'model': 'CR-V',
            'year': 2020,
            'vehicle_type': 'used',
            'source': 'domestic',
            'cost': 280000,
            'currency_id': self.currency.id,
        })

    # ── Rule: 評估人員可建立二手車評估報告 ─────────────────

    def test_create_appraisal_success(self):
        """建立評估報告，記錄車輛、評估人員、里程與車況等級"""
        appraisal = self.env['car.appraisal'].create({
            'vehicle_id': self.vehicle.id,
            'appraiser_id': self.appraiser.id,
            'appraisal_date': date(2025, 1, 15),
            'mileage': 85000,
            'condition_grade': 'B',
        })
        self.assertTrue(appraisal.exists())
        self.assertEqual(appraisal.vehicle_id, self.vehicle)
        self.assertEqual(appraisal.appraiser_id, self.appraiser)
        self.assertEqual(appraisal.mileage, 85000)
        self.assertEqual(appraisal.condition_grade, 'B')

    def test_appraisal_default_state_is_draft(self):
        """新建評估報告狀態應為草稿"""
        appraisal = self.env['car.appraisal'].create({
            'vehicle_id': self.vehicle.id,
            'appraiser_id': self.appraiser.id,
            'mileage': 50000,
            'condition_grade': 'A',
        })
        self.assertEqual(appraisal.state, 'draft')

    def test_appraisal_state_can_be_done(self):
        """評估完成後狀態應變為「已評估」"""
        appraisal = self.env['car.appraisal'].create({
            'vehicle_id': self.vehicle.id,
            'appraiser_id': self.appraiser.id,
            'mileage': 85000,
            'condition_grade': 'B',
        })
        appraisal.write({'state': 'done'})
        self.assertEqual(appraisal.state, 'done')

    def test_name_sequence_generated_on_create(self):
        """建立評估報告後，name 應自動產生序號，不應仍為 'New'"""
        appraisal = self.env['car.appraisal'].create({
            'vehicle_id': self.vehicle.id,
            'appraiser_id': self.appraiser.id,
            'mileage': 85000,
            'condition_grade': 'B',
        })
        self.assertNotEqual(appraisal.name, 'New', "name 不應保留預設值 'New'")
        self.assertTrue(appraisal.name, "name 不應為空")

    def test_action_done(self):
        """呼叫 action_done() 後狀態應變為「已評估」"""
        appraisal = self.env['car.appraisal'].create({
            'vehicle_id': self.vehicle.id,
            'appraiser_id': self.appraiser.id,
            'mileage': 85000,
            'condition_grade': 'B',
        })
        self.assertEqual(appraisal.state, 'draft')
        appraisal.action_done()
        self.assertEqual(appraisal.state, 'done')

    def test_condition_grade_values(self):
        """車況等級應支援 A/B/C/D 四個選項"""
        for grade in ['A', 'B', 'C', 'D']:
            appraisal = self.env['car.appraisal'].create({
                'vehicle_id': self.vehicle.id,
                'appraiser_id': self.appraiser.id,
                'mileage': 50000,
                'condition_grade': grade,
            })
            self.assertEqual(appraisal.condition_grade, grade)

    def test_appraisal_with_items(self):
        """評估報告可包含多個評估項目"""
        appraisal = self.env['car.appraisal'].create({
            'vehicle_id': self.vehicle.id,
            'appraiser_id': self.appraiser.id,
            'mileage': 85000,
            'condition_grade': 'B',
        })
        self.env['car.appraisal.item'].create([
            {'appraisal_id': appraisal.id, 'item_code': 'EVL001', 'item_name': '引擎系統', 'result': 'pass'},
            {'appraisal_id': appraisal.id, 'item_code': 'EVL002', 'item_name': '底盤系統', 'result': 'pass'},
            {'appraisal_id': appraisal.id, 'item_code': 'EVL003', 'item_name': '外觀車身', 'result': 'pass'},
            {'appraisal_id': appraisal.id, 'item_code': 'EVL004', 'item_name': '內裝設備', 'result': 'pass'},
            {'appraisal_id': appraisal.id, 'item_code': 'EVL005', 'item_name': '電氣系統', 'result': 'pass'},
        ])
        self.assertEqual(len(appraisal.item_ids), 5)


@tagged('post_install', '-at_install')
class TestCarAppraisalItem(TransactionCase):
    """評估項目功能測試 — 對應 specs/features/used_car/二手車管理.feature"""

    def setUp(self):
        super().setUp()
        self.appraiser = self.env['res.users'].create({
            'name': '林評估B',
            'login': 'lin_appraiser_test_b',
        })
        self.currency = self.env['res.currency'].search([('name', '=', 'TWD')], limit=1)
        self.vehicle = self.env['car.vehicle'].create({
            'vin': 'USEDITEM001',
            'brand': 'Toyota',
            'model': 'Vios',
            'year': 2019,
            'vehicle_type': 'used',
            'source': 'domestic',
            'cost': 150000,
            'currency_id': self.currency.id,
        })
        self.appraisal = self.env['car.appraisal'].create({
            'vehicle_id': self.vehicle.id,
            'appraiser_id': self.appraiser.id,
            'mileage': 55000,
            'condition_grade': 'C',
        })

    def test_create_appraisal_item_pass(self):
        """評估項目可記錄通過結果"""
        item = self.env['car.appraisal.item'].create({
            'appraisal_id': self.appraisal.id,
            'item_code': 'EVL001',
            'item_name': '引擎系統',
            'result': 'pass',
        })
        self.assertEqual(item.result, 'pass')
        self.assertEqual(item.item_name, '引擎系統')
        self.assertEqual(item.appraisal_id, self.appraisal)

    def test_create_appraisal_item_fail(self):
        """評估項目可記錄不通過結果"""
        item = self.env['car.appraisal.item'].create({
            'appraisal_id': self.appraisal.id,
            'item_code': 'EVL003',
            'item_name': '外觀車身',
            'result': 'fail',
        })
        self.assertEqual(item.result, 'fail')

    def test_create_appraisal_item_na(self):
        """評估項目可記錄 N/A 結果"""
        item = self.env['car.appraisal.item'].create({
            'appraisal_id': self.appraisal.id,
            'item_code': 'EVL005',
            'item_name': '電氣系統',
            'result': 'na',
        })
        self.assertEqual(item.result, 'na')

    def test_appraisal_item_with_note(self):
        """評估項目可填寫備註"""
        item = self.env['car.appraisal.item'].create({
            'appraisal_id': self.appraisal.id,
            'item_code': 'EVL002',
            'item_name': '底盤系統',
            'result': 'fail',
            'note': '有輕微銹蝕，建議處理',
        })
        self.assertEqual(item.note, '有輕微銹蝕，建議處理')

    def test_item_cascade_delete_with_appraisal(self):
        """評估報告刪除時，評估項目應一併刪除（ondelete=cascade）"""
        self.env['car.appraisal.item'].create({
            'appraisal_id': self.appraisal.id,
            'item_code': 'EVL001',
            'item_name': '引擎系統',
            'result': 'pass',
        })
        item_count_before = self.env['car.appraisal.item'].search_count(
            [('appraisal_id', '=', self.appraisal.id)]
        )
        self.assertEqual(item_count_before, 1)
        self.appraisal.unlink()
        item_count_after = self.env['car.appraisal.item'].search_count(
            [('appraisal_id', 'in', [])]
        )
        self.assertEqual(item_count_after, 0)
