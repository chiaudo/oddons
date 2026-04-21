from datetime import date

from odoo.tests import TransactionCase, tagged
from odoo.tools import mute_logger


@tagged('post_install', '-at_install')
class TestCarVehicle(TransactionCase):
    """車輛庫存管理功能測試 — 對應 specs/features/vehicle/車輛庫存管理.feature"""

    def setUp(self):
        super().setUp()
        # Background：建立測試車輛
        self.vehicle_1 = self.env['car.vehicle'].create({
            'vin': 'VIN001234567',
            'brand': 'Toyota',
            'model': 'Camry 2.5',
            'year': 2025,
            'color': '白',
            'vehicle_type': 'new',
            'source': 'domestic',
            'status': 'in_stock',
            'cost': 850000,
            'list_price': 980000,
        })
        self.vehicle_2 = self.env['car.vehicle'].create({
            'vin': 'VIN001234568',
            'brand': 'BMW',
            'model': '520i',
            'year': 2025,
            'color': '黑',
            'vehicle_type': 'new',
            'source': 'imported',
            'status': 'in_stock',
            'cost': 1800000,
            'list_price': 2200000,
        })

    # ── Rule: 每輛車必須有唯一的 VIN ──────────────────────

    def test_create_vehicle_success(self):
        """車輛建立成功，基本欄位正確"""
        self.assertTrue(self.vehicle_1.exists())
        self.assertEqual(self.vehicle_1.vin, 'VIN001234567')
        self.assertEqual(self.vehicle_1.brand, 'Toyota')
        self.assertEqual(self.vehicle_1.status, 'in_stock')
        self.assertEqual(self.vehicle_1.vehicle_type, 'new')
        self.assertEqual(self.vehicle_1.source, 'domestic')

    def test_vin_uniqueness_constraint(self):
        """每輛車必須有唯一的 VIN — 重複 VIN 應被拒絕"""
        with mute_logger('odoo.sql_db'):
            with self.assertRaises(Exception):
                self.env['car.vehicle'].create({
                    'vin': 'VIN001234567',  # 已存在，應觸發唯一性約束
                    'brand': 'Honda',
                    'model': 'Civic',
                    'year': 2025,
                    'cost': 700000,
                })
                self.env.flush_all()

    # ── Rule: 進口車需記錄到貨日期與完稅成本 ──────────────

    def test_imported_vehicle_compute_is_imported(self):
        """進口車 is_imported 應為 True（compute: _compute_is_imported）"""
        self.assertTrue(
            self.vehicle_2.is_imported,
            "source='imported' 的車輛，is_imported 應為 True"
        )

    def test_domestic_vehicle_not_imported(self):
        """國產車 is_imported 應為 False"""
        self.assertFalse(
            self.vehicle_1.is_imported,
            "source='domestic' 的車輛，is_imported 應為 False"
        )

    def test_imported_vehicle_customs_fields_can_be_stored(self):
        """進口車可填寫原產地、到貨日期、完稅總成本"""
        self.vehicle_2.write({
            'origin_country': '德國',
            'arrival_date': date(2025, 1, 15),
            'customs_cost': 200000,
        })
        self.assertEqual(self.vehicle_2.origin_country, '德國')
        self.assertEqual(self.vehicle_2.arrival_date, date(2025, 1, 15))
        self.assertEqual(self.vehicle_2.customs_cost, 200000)

    def test_domestic_vehicle_no_customs_required(self):
        """國產車不需填寫關務資訊，建立時可省略"""
        domestic = self.env['car.vehicle'].create({
            'vin': 'DOMESTIC001',
            'brand': 'Toyota',
            'model': 'Vios',
            'year': 2025,
            'source': 'domestic',
            'cost': 500000,
        })
        self.assertTrue(domestic.exists())
        self.assertFalse(domestic.origin_country)
        self.assertFalse(domestic.arrival_date)

    # ── Rule: 車輛狀態依業務流程自動流轉 ──────────────────

    def test_status_can_be_set_to_reserved(self):
        """車輛狀態可從在庫變更為已預訂"""
        self.assertEqual(self.vehicle_1.status, 'in_stock')
        self.vehicle_1.write({'status': 'reserved'})
        self.assertEqual(self.vehicle_1.status, 'reserved')

    def test_status_can_be_set_to_sold(self):
        """車輛狀態可從已預訂變更為已售出"""
        self.vehicle_1.write({'status': 'reserved'})
        self.vehicle_1.write({'status': 'sold'})
        self.assertEqual(self.vehicle_1.status, 'sold')

    # ── Rule: 二手車欄位（compute: is_used）────────────────

    def test_used_vehicle_compute_is_used(self):
        """二手車 is_used 應為 True（compute: _compute_is_used）"""
        used = self.env['car.vehicle'].create({
            'vin': 'USED001234',
            'brand': 'Honda',
            'model': 'CR-V',
            'year': 2020,
            'vehicle_type': 'used',
            'source': 'domestic',
            'cost': 280000,
            'purchase_cost': 280000,
            'mileage': 85000,
            'condition_grade': 'B',
        })
        self.assertTrue(
            used.is_used,
            "vehicle_type='used' 的車輛，is_used 應為 True"
        )

    def test_new_vehicle_not_used(self):
        """新車 is_used 應為 False"""
        self.assertFalse(
            self.vehicle_1.is_used,
            "vehicle_type='new' 的車輛，is_used 應為 False"
        )

    def test_used_vehicle_stores_mileage_and_grade(self):
        """二手車可記錄里程、車況等級與收購成本"""
        used = self.env['car.vehicle'].create({
            'vin': 'USEDTEST001',
            'brand': 'Toyota',
            'model': 'Vios',
            'year': 2019,
            'vehicle_type': 'used',
            'source': 'domestic',
            'cost': 150000,
            'purchase_cost': 120000,
            'mileage': 55000,
            'condition_grade': 'B',
        })
        self.assertEqual(used.mileage, 55000)
        self.assertEqual(used.condition_grade, 'B')
        self.assertEqual(used.purchase_cost, 120000)

    def test_compute_name(self):
        """車輛顯示名稱應為「品牌 型號 年份」格式"""
        self.assertEqual(self.vehicle_1.name, 'Toyota Camry 2.5 2025')
        self.assertEqual(self.vehicle_2.name, 'BMW 520i 2025')
