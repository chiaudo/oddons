from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestCarSalespersonPerformance(TransactionCase):
    """業務員業績統計功能測試 — 對應 specs/features/sales/業績統計.feature"""

    def setUp(self):
        super().setUp()
        # Background：建立測試業務員與業績記錄
        self.salesperson_1 = self.env['res.users'].create({
            'name': '王小明',
            'login': 'wang_test_perf',
        })
        self.salesperson_2 = self.env['res.users'].create({
            'name': '陳大偉',
            'login': 'chen_test_perf',
        })
        self.currency = self.env['res.currency'].search([('name', '=', 'TWD')], limit=1)

        # EMP001：2025年1月業績（2台、1,810,000）
        self.perf_1 = self.env['car.salesperson.performance'].create({
            'salesperson_id': self.salesperson_1.id,
            'year': 2025,
            'month': 1,
            'units_sold': 2,
            'total_amount': 1810000,
            'total_profit': 210000,
            'target_units': 3,
            'target_amount': 2500000,
            'currency_id': self.currency.id,
        })

        # EMP002：2025年1月業績（1台、1,200,000）
        self.perf_2 = self.env['car.salesperson.performance'].create({
            'salesperson_id': self.salesperson_2.id,
            'year': 2025,
            'month': 1,
            'units_sold': 2,
            'total_amount': 1200000,
            'total_profit': 220000,
            'target_units': 2,
            'target_amount': 2000000,
            'currency_id': self.currency.id,
        })

    # ── Rule: 系統統計業務員月度銷售台數、金額與毛利 ──────────

    def test_performance_record_stores_monthly_stats(self):
        """業績記錄儲存月度銷售台數、金額與毛利"""
        self.assertEqual(self.perf_1.salesperson_id, self.salesperson_1)
        self.assertEqual(self.perf_1.year, 2025)
        self.assertEqual(self.perf_1.month, 1)
        self.assertEqual(self.perf_1.units_sold, 2)
        self.assertEqual(self.perf_1.total_amount, 1810000)
        self.assertEqual(self.perf_1.total_profit, 210000)

    # ── Rule: 系統顯示月度目標達成率 ──────────────────────────

    def test_compute_achievement_rate_units_partial(self):
        """台數達成率 = units_sold / target_units × 100（未達標約 66.7%）"""
        # 2 / 3 × 100 ≈ 66.67
        self.assertAlmostEqual(self.perf_1.achievement_rate_units, 66.67, places=1)

    def test_compute_achievement_rate_units_full(self):
        """台數達成率達標應為 100%"""
        # EMP002: 2 / 2 × 100 = 100.0
        self.assertAlmostEqual(self.perf_2.achievement_rate_units, 100.0, places=1)

    def test_compute_achievement_rate_amount(self):
        """金額達成率 = total_amount / target_amount × 100"""
        # 1,810,000 / 2,500,000 × 100 ≈ 72.4
        self.assertAlmostEqual(self.perf_1.achievement_rate_amount, 72.4, places=1)

    def test_compute_achievement_rate_units_zero_target(self):
        """目標為 0 時達成率應為 0（避免除以零）"""
        perf = self.env['car.salesperson.performance'].create({
            'salesperson_id': self.salesperson_1.id,
            'year': 2025,
            'month': 2,
            'units_sold': 3,
            'total_amount': 1000000,
            'target_units': 0,
            'target_amount': 0,
            'currency_id': self.currency.id,
        })
        self.assertEqual(perf.achievement_rate_units, 0.0)
        self.assertEqual(perf.achievement_rate_amount, 0.0)

    # ── Rule: 系統提供年度累計銷售預估 ───────────────────────

    def test_compute_annual_forecast(self):
        """年度預估銷售額 = total_amount × 12"""
        # 1,810,000 × 12 = 21,720,000
        self.assertEqual(self.perf_1.annual_forecast, 1810000 * 12)

    def test_compute_annual_forecast_positive(self):
        """年度預估銷售額應大於 0"""
        self.assertGreater(self.perf_1.annual_forecast, 0)
