from odoo import models, fields, _
from odoo.tools import SQL


class AccountIncomeExpenseReportHandler(models.AbstractModel):

    _name = 'account.income.expense.report.handler'
    _inherit = 'account.report.custom.handler'
    _description = 'Income & Expense Summary Custom Handler'

    def _custom_options_initializer(self, report, options, previous_options):

        super()._custom_options_initializer(report, options, previous_options)
        today = fields.Date.context_today(self)
        options['date']['date_to'] = fields.Date.to_string(today)
        options['date']['date_from'] = False
        options['date']['filter'] = 'today'

    def _report_custom_engine_income(self, expressions, options, date_scope, current_groupby, next_groupby, offset=0, limit=None, warnings=None):
     
        return self._get_income_expense_data('income', options, date_scope, current_groupby, offset, limit,)

    def _report_custom_engine_expense(self, expressions, options, date_scope, current_groupby, next_groupby, offset=0, limit=None, warnings=None):

        return self._get_income_expense_data('expense', options, date_scope, current_groupby, offset, limit,)

    def _get_income_expense_data(self, internal_group, options, date_scope, current_groupby, offset=0, limit=None):

        report = self.env['account.report'].browse(options['report_id'])

        domain = [('account_id.internal_group', '=', internal_group)]

        query = report._get_report_query(options, date_scope, domain=domain)

        if current_groupby == 'account_id':
            account_code_sql = self.env['account.account']._field_to_sql('account_move_line__account_id', 'code', query)
            query.left_join('account_move_line', 'account_id', 'account_account', 'id', 'account_id')

            sql_query = SQL(
                """
                SELECT
                    account_move_line__account_id.id AS groupby_key,
                    COALESCE(SUM(%(select_balance)s), 0.0) AS balance
                FROM %(table_references)s
                %(currency_table_join)s
                WHERE %(search_condition)s
                GROUP BY account_move_line__account_id.id
                ORDER BY MIN(%(account_code)s)
                OFFSET %(offset)s
                LIMIT %(limit)s
                """,
                select_balance=report._currency_table_apply_rate(SQL("account_move_line.balance"),),
                table_references=query.from_clause,
                currency_table_join=report._currency_table_aml_join(options),
                search_condition=query.where_clause,
                account_code=account_code_sql,
                offset=offset,
                limit=limit,
            )

            result = []
            for row in self.env.execute_query_dict(sql_query):
                result.append((
                    row['groupby_key'],
                    {
                        'balance': row['balance'],
                        'has_sublines': False,
                    },
                ))
            return result

        sql_query = SQL(
            """
            SELECT
                COALESCE(SUM(%(select_balance)s), 0.0) AS balance
            FROM %(table_references)s
            %(currency_table_join)s
            WHERE %(search_condition)s
            """,
            select_balance=report._currency_table_apply_rate(SQL("account_move_line.balance")),
            table_references=query.from_clause,
            currency_table_join=report._currency_table_aml_join(options),
            search_condition=query.where_clause,
        )

        rows = self.env.execute_query_dict(sql_query)
        balance = rows[0]['balance'] if rows else 0.0
        return {
            'balance': balance,
            'has_sublines': True,
        }
