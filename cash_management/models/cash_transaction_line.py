# -*- coding: utf-8 -*-

from odoo import api, fields, models


class CashTransactionLine(models.Model):
    _name = 'cash.transaction.line'
    _description = 'Cash Transaction Line'
    _order = 'sequence, id'

    sequence = fields.Integer(default=10)
    transaction_id = fields.Many2one(
        comodel_name='cash.transaction',
        string='Cash Transaction',
        required=True,
        ondelete='cascade',
        index=True,
    )
    cash_code_id = fields.Many2one(
        comodel_name='cash.code.master',
        string='Cash Code',
        required=True,
        domain=[('active_status', '=', True)],
        ondelete='restrict',
    )
    cash_description = fields.Char(
        string='Cash Description',
        readonly=True,
        store=True,
        compute='_compute_cash_description',
    )
    line_description = fields.Char(
        string='Line Description',
    )
    currency_id = fields.Many2one(
        comodel_name='res.currency',
        string='Currency',
        required=True,
        default=lambda self: self.env.company.currency_id,
    )
    amount = fields.Monetary(
        string='Amount',
        required=True,
        currency_field='currency_id',
    )

    @api.depends('cash_code_id')
    def _compute_cash_description(self):
        for line in self:
            line.cash_description = line.cash_code_id.cash_description if line.cash_code_id else False
