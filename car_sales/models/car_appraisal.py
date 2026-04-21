from odoo import api, fields, models
from odoo.exceptions import ValidationError


class CarAppraisal(models.Model):
    _name = 'car.appraisal'
    _description = '二手車車況評估報告'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'appraisal_date desc, id desc'

    # ── 基本識別 ──────────────────────────────────────────
    name = fields.Char(
        string='評估編號',
        required=True,
        default='New',
        copy=False,
    )

    # ── 關聯 ──────────────────────────────────────────────
    vehicle_id = fields.Many2one(
        'car.vehicle',
        string='車輛',
    )
    appraiser_id = fields.Many2one(
        'res.users',
        string='評估人員',
        required=True,
    )

    # ── 評估資訊 ──────────────────────────────────────────
    appraisal_date = fields.Date(
        string='評估日期',
        default=fields.Date.today,
    )
    mileage = fields.Integer(
        string='里程（km）',
        required=True,
    )
    condition_grade = fields.Selection(
        selection=[
            ('A', 'A - 極佳'),
            ('B', 'B - 良好'),
            ('C', 'C - 普通'),
            ('D', 'D - 需修繕'),
        ],
        string='車況等級',
        required=True,
    )
    state = fields.Selection(
        selection=[
            ('draft', '草稿'),
            ('done', '已評估'),
        ],
        string='狀態',
        default='draft',
        tracking=True,
    )

    # ── 評估項目 ──────────────────────────────────────────
    item_ids = fields.One2many(
        'car.appraisal.item',
        'appraisal_id',
        string='評估項目',
    )

    # ── Create override ───────────────────────────────────
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('car.appraisal') or 'New'
        return super().create(vals_list)

    # ── Action Methods ────────────────────────────────────
    def action_done(self):
        """完成評估，狀態變為已評估"""
        for record in self:
            record.state = 'done'
