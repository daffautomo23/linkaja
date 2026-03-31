# -*- coding: utf-8 -*-

from odoo import _, api, fields, models
from odoo.exceptions import UserError


class CashCodeMaster(models.Model):
    _name = 'cash.code.master'
    _description = 'Cash Code Master'
    _order = 'cash_code asc'
    _rec_name = 'cash_code'

    cash_code = fields.Char(
        string='Cash Code',
        required=True,
        size=50,
        copy=False,
    )
    cash_description = fields.Char(
        string='Cash Description',
        required=True,
    )
    expenses_account_id = fields.Many2one(
        comodel_name='account.account',
        string='Expenses Account',
        required=True,
        ondelete='restrict',
        domain=[('account_type', 'like', 'expense')],
    )
    active_status = fields.Boolean(
        string='Active Status',
        default=True,
    )

    _sql_constraints = [
        (
            'unique_cash_code',
            'UNIQUE(cash_code)',
            'Cash Code sudah terdaftar. Gunakan kode yang berbeda.',
        ),
    ]

    @api.depends('cash_code', 'cash_description')
    def _compute_display_name(self):
        for rec in self:
            rec.display_name = '[%s] %s' % (rec.cash_code or '', rec.cash_description or '')

    @api.model
    def _name_search(self, name, domain=None, operator='ilike', limit=None, order=None):
        domain = domain or []
        if name:
            domain = ['|', ('cash_code', operator, name), ('cash_description', operator, name)] + domain
        return self._search(domain, limit=limit, order=order)

    def unlink(self):
        raise UserError(
            _('Data Cash Code Master tidak dapat dihapus.')
        )
