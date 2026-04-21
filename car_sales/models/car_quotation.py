from datetime import timedelta

from odoo import api, fields, models


class CarQuotation(models.Model):
    _name = 'car.quotation'
    _description = '車輛銷售報價單（VIN 綁定，一單一車）'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'id desc'

    # ── 基本識別 ──────────────────────────────────────────
    name = fields.Char(
        string='報價單號',
        required=True,
        readonly=True,
        default='New',
        copy=False,
    )

    # ── 關聯 ──────────────────────────────────────────────
    vehicle_id = fields.Many2one(
        'car.vehicle',
        string='車輛（VIN）',
        required=True,
        domain=[('status', '=', 'in_stock')],
    )
    customer_id = fields.Many2one(
        'res.partner',
        string='客戶',
        required=True,
    )
    salesperson_id = fields.Many2one(
        'res.users',
        string='業務員',
        required=True,
        default=lambda self: self.env.user,
    )
    order_id = fields.Many2one(
        'car.order',
        string='銷售訂單',
        readonly=True,
    )

    # ── 金額 ──────────────────────────────────────────────
    currency_id = fields.Many2one(
        'res.currency',
        string='幣別',
    )
    sale_price = fields.Monetary(
        string='售價',
        required=True,
        currency_field='currency_id',
    )

    # ── 付款方式 ──────────────────────────────────────────
    payment_method = fields.Selection(
        selection=[
            ('cash', '現金'),
            ('loan', '銀行貸款'),
        ],
        string='付款方式',
    )

    # ── 狀態 ──────────────────────────────────────────────
    state = fields.Selection(
        selection=[
            ('draft', '草稿'),
            ('submitted', '已提交'),
            ('approved', '已核准'),
            ('rejected', '已退回'),
            ('expired', '已過期'),
            ('converted', '已轉訂單'),
        ],
        string='狀態',
        default='draft',
        tracking=True,
    )
    rejection_reason = fields.Text(string='退回原因')

    # ── Compute 欄位 ──────────────────────────────────────
    expiry_date = fields.Date(
        string='有效期限',
        compute='_compute_expiry_date',
        store=True,
        depends=['create_date'],
        help='建立日期 + 30 天',
    )
    cost = fields.Monetary(
        string='成本',
        compute='_compute_cost',
        currency_field='currency_id',
        depends=['vehicle_id', 'vehicle_id.cost', 'vehicle_id.purchase_cost', 'vehicle_id.vehicle_type'],
    )
    gross_profit = fields.Monetary(
        string='毛利金額',
        compute='_compute_gross_profit',
        currency_field='currency_id',
        depends=['sale_price', 'cost'],
    )
    gross_margin = fields.Float(
        string='毛利率（%）',
        compute='_compute_gross_margin',
        depends=['gross_profit', 'sale_price'],
    )
    is_below_threshold = fields.Boolean(
        string='毛利率低於門檻',
        compute='_compute_is_below_threshold',
        depends=['gross_margin'],
    )

    # ── Compute Methods ───────────────────────────────────
    @api.depends('create_date')
    def _compute_expiry_date(self):
        """有效期限 = 建立日期 + 30 天"""
        for record in self:
            if record.create_date:
                record.expiry_date = record.create_date.date() + timedelta(days=30)
            else:
                record.expiry_date = fields.Date.today() + timedelta(days=30)

    @api.depends('vehicle_id', 'vehicle_id.cost', 'vehicle_id.purchase_cost', 'vehicle_id.vehicle_type')
    def _compute_cost(self):
        """成本：新車取 vehicle_id.cost，二手車取 vehicle_id.purchase_cost"""
        for record in self:
            vehicle = record.vehicle_id
            if not vehicle:
                record.cost = 0.0
            elif vehicle.vehicle_type == 'used':
                record.cost = vehicle.purchase_cost or 0.0
            else:
                record.cost = vehicle.cost or 0.0

    @api.depends('sale_price', 'cost')
    def _compute_gross_profit(self):
        """毛利金額 = 售價 - 成本"""
        for record in self:
            record.gross_profit = record.sale_price - record.cost

    @api.depends('gross_profit', 'sale_price')
    def _compute_gross_margin(self):
        """毛利率（%）= 毛利金額 / 售價 × 100"""
        for record in self:
            if record.sale_price:
                record.gross_margin = record.gross_profit / record.sale_price * 100.0
            else:
                record.gross_margin = 0.0

    @api.depends('gross_margin')
    def _compute_is_below_threshold(self):
        """毛利率低於 10% 時 is_below_threshold = True"""
        for record in self:
            record.is_below_threshold = record.gross_margin < 10.0

    # ── Action Methods ────────────────────────────────────
    def action_submit(self):
        """業務員提交報價單，狀態變為「已提交」"""
        for record in self:
            record.state = 'submitted'

    def action_approve(self):
        """主管核准報價單，狀態變為「已核准」"""
        for record in self:
            record.state = 'approved'

    def action_reject(self):
        """主管退回報價單，狀態變為「已退回」"""
        for record in self:
            record.state = 'rejected'

    def action_convert_to_order(self):
        """業務員將核准的報價單轉為銷售訂單"""
        for record in self:
            order = self.env['car.order'].create({
                'quotation_id': record.id,
                'vehicle_id': record.vehicle_id.id,
                'customer_id': record.customer_id.id,
                'salesperson_id': record.salesperson_id.id,
                'sale_price': record.sale_price,
                'currency_id': record.currency_id.id,
                'payment_method': record.payment_method,
            })
            record.vehicle_id.status = 'reserved'
            record.order_id = order
            record.state = 'converted'

    # ── Create override ───────────────────────────────────
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code(
                    'car.quotation'
                ) or 'New'
        return super().create(vals_list)
