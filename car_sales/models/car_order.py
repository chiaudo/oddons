from odoo import api, fields, models


class CarOrder(models.Model):
    _name = 'car.order'
    _description = '車輛銷售正式訂單'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'id desc'

    # ── 基本識別 ──────────────────────────────────────────
    name = fields.Char(
        string='訂單號',
        required=True,
        readonly=True,
        default='New',
        copy=False,
    )

    # ── 來源報價單 ────────────────────────────────────────
    quotation_id = fields.Many2one(
        'car.quotation',
        string='來源報價單',
        readonly=True,
    )

    # ── 車輛與客戶 ────────────────────────────────────────
    vehicle_id = fields.Many2one(
        'car.vehicle',
        string='車輛（VIN）',
        readonly=True,
    )
    customer_id = fields.Many2one(
        'res.partner',
        string='客戶',
        readonly=True,
    )
    salesperson_id = fields.Many2one(
        'res.users',
        string='業務員',
        readonly=True,
    )

    # ── 金額 ──────────────────────────────────────────────
    currency_id = fields.Many2one(
        'res.currency',
        string='幣別',
    )
    sale_price = fields.Monetary(
        string='售價',
        readonly=True,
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
            ('confirmed', '已確認'),
            ('delivered', '已交車'),
        ],
        string='狀態',
        default='confirmed',
        tracking=True,
    )

    # ── 交車紀錄 ──────────────────────────────────────────
    delivery_id = fields.Many2one(
        'car.delivery',
        string='交車紀錄',
        readonly=True,
    )

    # ── Create override ───────────────────────────────────
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code(
                    'car.order'
                ) or 'New'
        return super().create(vals_list)
