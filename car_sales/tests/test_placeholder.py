from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestPlaceholder(TransactionCase):

    def test_module_installed(self):
        """驗證模組已正確安裝"""
        module = self.env['ir.module.module'].search([
            ('name', '=', 'car_sales'),
            ('state', '=', 'installed'),
        ])
        self.assertTrue(module, '模組應已安裝')
