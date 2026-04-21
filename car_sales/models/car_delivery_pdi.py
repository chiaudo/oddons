from odoo import fields, models


class CarDeliveryPdi(models.Model):
    _name = 'car.delivery.pdi'
    _description = '交車前檢查（PDI）固定 5 項清單'
    _order = 'item_code'

    # ── 關聯 ──────────────────────────────────────────────
    delivery_id = fields.Many2one(
        'car.delivery',
        string='交車紀錄',
        required=True,
        ondelete='cascade',
    )

    # ── 項目資訊 ──────────────────────────────────────────
    item_code = fields.Char(string='項目代碼')
    item_name = fields.Char(string='檢查項目', required=True)
    result = fields.Selection(
        selection=[
            ('pass', '通過'),
            ('fail', '不通過'),
        ],
        string='檢查結果',
        required=True,
    )

    # ── Display name ──────────────────────────────────────
    name = fields.Char(
        string='項目名稱',
        related='item_name',
        store=True,
    )
