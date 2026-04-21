from odoo import api, fields, models
from odoo.exceptions import ValidationError


class CarVehicle(models.Model):
    _name = 'car.vehicle'
    _description = '汽車庫存主檔（新車 + 二手車共用，vehicle_type 欄位區分）'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'id desc'

    # ── 基本識別 ─────────────────────────────────────────
    name = fields.Char(
        string='車輛名稱',
        compute='_compute_name',
        store=True,
    )
    vin = fields.Char(
        string='VIN（車身號碼）',
        required=True,
        index=True,
        copy=False,
        help='全球唯一車身識別碼',
    )
    brand = fields.Char(string='品牌', required=True)
    model = fields.Char(string='型號', required=True)
    year = fields.Integer(string='年份', required=True)
    color = fields.Char(string='顏色')

    # ── 分類 ─────────────────────────────────────────────
    vehicle_type = fields.Selection(
        selection=[
            ('new', '新車'),
            ('used', '二手車'),
        ],
        string='車輛類型',
        default='new',
        required=True,
    )
    source = fields.Selection(
        selection=[
            ('domestic', '國產'),
            ('imported', '進口'),
        ],
        string='車輛來源',
        default='domestic',
    )
    status = fields.Selection(
        selection=[
            ('in_stock', '在庫'),
            ('reserved', '已預訂'),
            ('sold', '已售出'),
        ],
        string='車輛狀態',
        default='in_stock',
        tracking=True,
    )

    # ── 金額 ─────────────────────────────────────────────
    currency_id = fields.Many2one(
        'res.currency',
        string='幣別',
        default=lambda self: self.env['res.currency'].search(
            [('name', '=', 'TWD')], limit=1
        ),
    )
    cost = fields.Monetary(
        string='成本',
        required=True,
        currency_field='currency_id',
    )
    list_price = fields.Monetary(
        string='建議售價',
        currency_field='currency_id',
    )

    # ── 進口車專屬 ────────────────────────────────────────
    origin_country = fields.Char(string='原產地')
    arrival_date = fields.Date(string='到貨日期')
    customs_cost = fields.Monetary(
        string='完稅總成本',
        currency_field='currency_id',
        help='CIF + 關稅 + 貨物稅（手動填入）',
    )

    # ── 二手車專屬 ────────────────────────────────────────
    mileage = fields.Integer(string='里程（km）')
    condition_grade = fields.Selection(
        selection=[
            ('A', 'A - 極佳'),
            ('B', 'B - 良好'),
            ('C', 'C - 普通'),
            ('D', 'D - 需修繕'),
        ],
        string='車況等級',
    )
    purchase_cost = fields.Monetary(
        string='收購成本（二手車）',
        currency_field='currency_id',
    )

    # ── 關聯 ─────────────────────────────────────────────
    quotation_ids = fields.One2many(
        'car.quotation',
        'vehicle_id',
        string='報價單',
    )
    appraisal_id = fields.Many2one(
        'car.appraisal',
        string='評估報告',
    )

    # ── Compute 欄位 ──────────────────────────────────────
    is_imported = fields.Boolean(
        string='是否進口車',
        compute='_compute_is_imported',
    )
    is_used = fields.Boolean(
        string='是否二手車',
        compute='_compute_is_used',
    )

    # ── Compute Methods ───────────────────────────────────
    @api.depends('brand', 'model', 'year')
    def _compute_name(self):
        """車輛顯示名稱 = 品牌 型號 年份"""
        for record in self:
            parts = filter(None, [record.brand, record.model, str(record.year) if record.year else ''])
            record.name = ' '.join(parts)

    @api.depends('source')
    def _compute_is_imported(self):
        """後置（狀態）- source == imported 時 is_imported = True"""
        for record in self:
            record.is_imported = record.source == 'imported'

    @api.depends('vehicle_type')
    def _compute_is_used(self):
        """後置（狀態）- vehicle_type == used 時 is_used = True"""
        for record in self:
            record.is_used = record.vehicle_type == 'used'

    # ── Constrains ────────────────────────────────────────
    @api.constrains('vin')
    def _check_vin_unique(self):
        """每輛車必須有唯一的 VIN"""
        for record in self:
            if record.vin and self.search_count(
                [('vin', '=', record.vin), ('id', '!=', record.id)]
            ) > 0:
                raise ValidationError('VIN 已存在，無法重複建立')
