from odoo import fields, models


class CarAppraisalItem(models.Model):
    _name = 'car.appraisal.item'
    _description = '二手車評估清單項目（固定 5 項）'
    _order = 'item_code'

    # ── 關聯 ──────────────────────────────────────────────
    appraisal_id = fields.Many2one(
        'car.appraisal',
        string='評估報告',
        required=True,
        ondelete='cascade',
    )

    # ── 項目資訊 ──────────────────────────────────────────
    item_code = fields.Char(string='項目代碼')
    item_name = fields.Char(string='評估項目', required=True)
    result = fields.Selection(
        selection=[
            ('pass', '通過'),
            ('fail', '不通過'),
            ('na', 'N/A'),
        ],
        string='評估結果',
        required=True,
    )
    note = fields.Text(string='備註')

    # ── Display Name ──────────────────────────────────────
    name = fields.Char(
        string='項目名稱',
        related='item_name',
        store=True,
    )
