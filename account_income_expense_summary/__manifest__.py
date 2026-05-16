{
    'name': 'Resumen de Ingresos y Gastos',
    'version': '19.0.1.0.0',
    'category': 'Accounting/Reporting',
    'summary': 'Reporte de saldos acumulados de ingresos y gastos',
    'description': """
        Muestra los saldos totales acumulados a la fecha actual,
        divididos en secciones de Ingresos y Gastos.
        Al hacer clic en cada sección se despliega el detalle
        de cuentas con su código, nombre y saldo.
    """,
    'author': 'Marco Esquivel Hernandez',
    'depends': ['account_reports'],
    'data': ['data/income_expense_report.xml'],
    'installable': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
