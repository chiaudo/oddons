from odoo.tests import HttpCase, tagged


@tagged('post_install', '-at_install')
class TestCarSalesUI(HttpCase):
    """Car Sales UI Tour 測試 — HttpCase"""

    def setUp(self):
        super().setUp()
        # 確保 admin 具有 car_sales_manager 群組權限（implies user 群組）
        # 這讓 admin 可以看到業績統計選單
        # 確保 admin 具有 car_sales 群組權限（業績統計選單需要）
        admin = self.env.ref('base.user_admin')
        group_links = []
        for group_ref in [
            'car_sales.group_car_sales_manager',
            'car_sales.group_car_sales_warehouse',
        ]:
            group = self.env.ref(group_ref, raise_if_not_found=False)
            if group:
                group_links.append((4, group.id))
        if group_links:
            admin.write({'group_ids': group_links})

    def test_car_vehicle_create_tour(self):
        """Tour 1: 建立國產新車 — 驗證車輛建立表單操作流程"""
        self.start_tour(
            "/odoo/action-car_sales.car_sales_car_vehicle_action",
            "test_car_vehicle_create_tour",
            login="admin",
        )

    def test_car_vehicle_imported_fields_tour(self):
        """Tour 2: 進口車欄位顯示 — 驗證選擇進口後才顯示海關相關欄位"""
        self.start_tour(
            "/odoo/action-car_sales.car_sales_car_vehicle_action",
            "test_car_vehicle_imported_fields_tour",
            login="admin",
        )

    def test_car_salesperson_performance_list_tour(self):
        """Tour 3: 業績統計列表 — 驗證業績資料正確顯示各欄位"""
        currency = self.env['res.currency'].search([('name', '=', 'TWD')], limit=1)
        # 使用 admin 帳號的 id 建立業績，避免 record rule（業務員只能看自己的業績）
        admin = self.env.ref('base.user_admin')
        self.env['car.salesperson.performance'].create({
            'salesperson_id': admin.id,
            'year': 2025,
            'month': 1,
            'units_sold': 2,
            'total_amount': 1810000,
            'total_profit': 210000,
            'target_units': 3,
            'target_amount': 2500000,
            'currency_id': currency.id if currency else False,
        })
        self.start_tour(
            "/odoo/action-car_sales.car_sales_car_salesperson_performance_action",
            "test_car_salesperson_performance_list_tour",
            login="admin",
        )
