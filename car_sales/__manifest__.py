{
    'name': 'Car Sales',
    'version': '19.0.1.0.0',
    'category': 'Uncategorized',
    'summary': '汽車銷售管理系統（報價、訂單、庫存、交車、業績）',
    'description': '''
完整的汽車銷售管理流程，包含：
- 車輛庫存管理（新車 / 進口車 / 二手車）
- 報價單與利潤分析
- 主管審核工作流
- 銷售訂單與交車作業（PDI）
- 業務員月度業績統計與年度預估
    ''',
    'author': 'Custom',
    'license': 'LGPL-3',
    'depends': ['base', 'mail'],
    'data': [
        'data/car_appraisal_sequence.xml',
        'data/car_quotation_sequence.xml',
        'data/car_order_sequence.xml',
        'data/car_delivery_sequence.xml',
        'security/car_sales_security.xml',
        'security/ir.model.access.csv',
        'views/car_vehicle_views.xml',
        'views/car_salesperson_performance_views.xml',
        'views/car_appraisal_views.xml',
        'views/car_quotation_views.xml',
        'views/car_order_views.xml',
        'views/car_delivery_views.xml',
        'views/car_sales_menus.xml',
    ],
    'assets': {
        'web.assets_tests': [
            'car_sales/static/tests/tours/test_car_vehicle_create_tour.js',
            'car_sales/static/tests/tours/test_car_vehicle_imported_fields_tour.js',
            'car_sales/static/tests/tours/test_car_salesperson_performance_list_tour.js',
        ],
    },
    'demo': [],
    'application': True,
    'installable': True,
    'auto_install': False,
}
