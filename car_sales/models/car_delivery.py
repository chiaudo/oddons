from odoo import api, fields, models


class CarDelivery(models.Model):
    _name = 'car.delivery'
    _description = '交車紀錄與 PDI 前檢查'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'id desc'

    # ── 基本欄位 ──────────────────────────────────────────
    name = fields.Char(
        string='交車編號',
        required=True,
        readonly=True,
        default='New',
        copy=False,
    )

    # ── 關聯 ──────────────────────────────────────────────
    order_id = fields.Many2one(
        'car.order',
        string='銷售訂單',
        required=True,
    )
    vehicle_id = fields.Many2one(
        'car.vehicle',
        string='車輛',
        related='order_id.vehicle_id',
        readonly=True,
    )
    warehouse_staff_id = fields.Many2one(
        'res.users',
        string='倉庫人員',
        required=True,
    )

    # ── 日期與狀態 ────────────────────────────────────────
    delivery_date = fields.Date(string='交車日期')
    state = fields.Selection(
        selection=[
            ('draft', '待 PDI'),
            ('pdi_done', 'PDI 完成'),
            ('done', '已交車'),
        ],
        string='狀態',
        default='draft',
        tracking=True,
    )

    # ── PDI 項目 ──────────────────────────────────────────
    pdi_item_ids = fields.One2many(
        'car.delivery.pdi',
        'delivery_id',
        string='PDI 項目',
    )

    # ── Compute 欄位 ─────────────────────────────────────
    pdi_all_passed = fields.Boolean(
        string='PDI 全部通過',
        compute='_compute_pdi_all_passed',
        depends=['pdi_item_ids.result'],
    )

    # ── Create override ───────────────────────────────────
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code(
                    'car.delivery'
                ) or 'New'
        return super().create(vals_list)

    # ── Compute Methods ──────────────────────────────────
    @api.depends('pdi_item_ids.result')
    def _compute_pdi_all_passed(self):
        """後置（狀態）- PDI 全部項目通過時為 True，無項目或有 fail 時為 False"""
        for record in self:
            items = record.pdi_item_ids
            if not items:
                record.pdi_all_passed = False
            else:
                record.pdi_all_passed = all(item.result == 'pass' for item in items)

    # ── Action Methods ───────────────────────────────────
    def action_complete_delivery(self):
        """完成交車，更新車輛狀態為 sold，訂單狀態為 delivered，更新業績統計"""
        for record in self:
            record.state = 'done'
            if record.order_id:
                record.order_id.state = 'delivered'
                if record.order_id.vehicle_id:
                    record.order_id.vehicle_id.status = 'sold'
                # 更新業績統計
                order = record.order_id
                salesperson = order.salesperson_id
                if salesperson:
                    today = record.delivery_date or fields.Date.today()
                    Performance = self.env['car.salesperson.performance']
                    perf = Performance.search([
                        ('salesperson_id', '=', salesperson.id),
                        ('year', '=', today.year),
                        ('month', '=', today.month),
                    ], limit=1)
                    gross_profit = order.quotation_id.gross_profit if order.quotation_id else 0.0
                    if perf:
                        perf.units_sold += 1
                        perf.total_amount += order.sale_price
                        perf.total_profit += gross_profit
                    else:
                        currency = order.currency_id or self.env.company.currency_id
                        Performance.create({
                            'salesperson_id': salesperson.id,
                            'year': today.year,
                            'month': today.month,
                            'units_sold': 1,
                            'currency_id': currency.id,
                            'total_amount': order.sale_price,
                            'total_profit': gross_profit,
                        })
