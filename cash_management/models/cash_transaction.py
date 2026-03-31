# -*- coding: utf-8 -*-

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class CashTransaction(models.Model):
    _name = 'cash.transaction'
    _description = 'Cash Transaction'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'transaction_date desc, name desc'

    name = fields.Char(
        string='Transaction Number',
        readonly=True,
        copy=False,
        default='New',
        tracking=True,
    )
    transaction_date = fields.Date(
        string='Transaction Date',
        required=True,
        default=fields.Date.today,
        tracking=True,
    )
    accounting_date = fields.Date(
        string='Accounting Date',
        required=True,
        default=fields.Date.today,
        tracking=True,
    )
    bank_id = fields.Many2one(
        comodel_name='account.journal',
        string='Bank',
        required=True,
        domain=[('type', 'in', ['bank', 'cash'])],
        tracking=True,
    )
    remarks = fields.Text(
        string='Remarks',
    )
    attachment_ids = fields.Many2many(
        comodel_name='ir.attachment',
        relation='cash_transaction_attachment_rel',
        column1='transaction_id',
        column2='attachment_id',
        string='Attachment',
    )
    total_amount = fields.Monetary(
        string='Total Transaction',
        compute='_compute_total_amount',
        store=True,
        currency_field='company_currency_id',
    )
    state = fields.Selection(
        selection=[
            ('draft', 'Draft'),
            ('pending_approval', 'Pending Approval'),
            ('approved', 'Approved'),
            ('canceled', 'Canceled'),
        ],
        string='State',
        default='draft',
        required=True,
        tracking=True,
        copy=False,
    )
    move_id = fields.Many2one(
        comodel_name='account.move',
        string='Journal Entry',
        readonly=True,
        copy=False,
    )
    line_ids = fields.One2many(
        comodel_name='cash.transaction.line',
        inverse_name='transaction_id',
        string='Line Transaction',
    )
    company_id = fields.Many2one(
        comodel_name='res.company',
        string='Company',
        required=True,
        default=lambda self: self.env.company,
    )
    company_currency_id = fields.Many2one(
        comodel_name='res.currency',
        related='company_id.currency_id',
        string='Company Currency',
        store=True,
    )

    @api.depends('line_ids.amount')
    def _compute_total_amount(self):
        for rec in self:
            rec.total_amount = sum(rec.line_ids.mapped('amount'))

    @api.constrains('transaction_date', 'accounting_date')
    def _check_dates(self):
        for rec in self:
            if rec.transaction_date and rec.accounting_date and rec.transaction_date < rec.accounting_date:
                raise ValidationError(
                    _('Transaction Date tidak boleh lebih kecil dari Accounting Date.')
                )

    def unlink(self):
        for rec in self:
            if rec.state != 'draft':
                raise UserError(
                    _('Hanya transaksi dengan status Draft yang dapat dihapus.')
                )
        return super().unlink()

    def action_submit(self):
        for rec in self:
            if rec.state != 'draft':
                raise UserError(_('Hanya transaksi Draft yang dapat di-submit.'))
            if not rec.line_ids:
                raise UserError(_('Minimal ada satu baris transaksi sebelum submit.'))
            if rec.name == 'New':
                rec.name = self.env['ir.sequence'].next_by_code('cash.transaction') or 'New'
            rec.write({'state': 'pending_approval'})

    def action_approve(self):
        for rec in self:
            if rec.state != 'pending_approval':
                raise UserError(_('Hanya transaksi Pending Approval yang dapat disetujui.'))
            move = rec._create_journal_entry()
            rec.write({'state': 'approved', 'move_id': move.id})

    def action_cancel(self):
        for rec in self:
            if rec.state == 'canceled':
                raise UserError(_('Transaksi sudah berstatus Canceled.'))
            if rec.move_id and rec.move_id.state == 'posted':
                rec.move_id.button_cancel()
            rec.write({'state': 'canceled'})

    def _create_journal_entry(self):
        self.ensure_one()
        credit_account = self.bank_id.default_account_id
        if not credit_account:
            raise UserError(
                _('Jurnal Bank "%s" tidak memiliki akun default. '
                  'Setel akun pada konfigurasi jurnal terlebih dahulu.') % self.bank_id.name
            )

        move_lines = []

        for line in self.line_ids:
            debit_account = line.cash_code_id.expenses_account_id
            if not debit_account:
                raise UserError(
                    _('Cash Code "%s" tidak memiliki Expenses Account.')
                    % line.cash_code_id.cash_code
                )
            move_lines.append((0, 0, {
                'account_id': debit_account.id,
                'name': line.line_description or line.cash_description,
                'debit': line.amount,
                'credit': 0.0,
                'currency_id': line.currency_id.id if line.currency_id else False,
            }))

        move_lines.append((0, 0, {
            'account_id': credit_account.id,
            'name': self.remarks or self.name,
            'debit': 0.0,
            'credit': self.total_amount,
        }))

        move = self.env['account.move'].create({
            'move_type': 'entry',
            'date': self.accounting_date,
            'journal_id': self.bank_id.id,
            'ref': self.name,
            'line_ids': move_lines,
        })
        move.action_post()
        return move
