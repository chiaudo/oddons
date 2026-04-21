from odoo import api, fields, models


class CarSalespersonPerformance(models.Model):
    _name = 'car.salesperson.performance'
    _description = '業務員月度業績統計（由系統自動彙整，不可手動修改）'
    _order = 'year desc, month desc'

    # ── 基本識別 ──────────────────────────────────────────
    salesperson_id = fields.Many2one(
        'res.users',
        string='業務員',
        required=True,
    )
    year = fields.Integer(string='年度', required=True)
    month = fields.Integer(string='月份', required=True)

    # ── 銷售數據 ──────────────────────────────────────────
    units_sold = fields.Integer(string='銷售台數', default=0)
    currency_id = fields.Many2one(
        'res.currency',
        string='幣別',
    )
    total_amount = fields.Monetary(
        string='銷售金額',
        currency_field='currency_id',
    )
    total_profit = fields.Monetary(
        string='毛利金額',
        currency_field='currency_id',
    )

    # ── 目標 ──────────────────────────────────────────────
    target_units = fields.Integer(string='目標台數')
    target_amount = fields.Monetary(
        string='目標金額',
        currency_field='currency_id',
    )

    # ── Compute 欄位 ──────────────────────────────────────
    achievement_rate_units = fields.Float(
        string='台數達成率（%）',
        compute='_compute_achievement_rate_units',
        depends=['units_sold', 'target_units'],
    )
    achievement_rate_amount = fields.Float(
        string='金額達成率（%）',
        compute='_compute_achievement_rate_amount',
        depends=['total_amount', 'target_amount'],
    )
    annual_forecast = fields.Monetary(
        string='年度預估銷售額',
        compute='_compute_annual_forecast',
        currency_field='currency_id',
        help='月均銷售金額 × 12',
    )

    # ── Compute Methods ───────────────────────────────────
    @api.depends('units_sold', 'target_units')
    def _compute_achievement_rate_units(self):
        """台數達成率 = units_sold / target_units × 100"""
        for record in self:
            if record.target_units:
                record.achievement_rate_units = record.units_sold / record.target_units * 100.0
            else:
                record.achievement_rate_units = 0.0

    @api.depends('total_amount', 'target_amount')
    def _compute_achievement_rate_amount(self):
        """金額達成率 = total_amount / target_amount × 100"""
        for record in self:
            if record.target_amount:
                record.achievement_rate_amount = record.total_amount / record.target_amount * 100.0
            else:
                record.achievement_rate_amount = 0.0

    @api.depends('total_amount')
    def _compute_annual_forecast(self):
        """年度預估銷售額 = total_amount × 12"""
        for record in self:
            record.annual_forecast = record.total_amount * 12
