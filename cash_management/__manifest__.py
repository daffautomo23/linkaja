# -*- coding: utf-8 -*-
{
    'name': 'Cash Management',
    'version': '17.0.1.0.0',
    'summary': 'Master data kode cash dan pencatatan transaksi kas/bank',
    'description': """
        Modul Cash Management menyediakan dua fitur utama:

        1. Cash Code Master
           - Master data kode kas berikut deskripsi dan relasi ke akun biaya.
           - Data tidak dapat dihapus setelah tersimpan.

        2. Cash Transaction
           - Pencatatan pengeluaran langsung ke kas/bank tanpa melalui Vendor Bill.
           - Alur persetujuan: Draft → Pending Approval → Approved / Canceled.
           - Jurnal akuntansi terbentuk otomatis saat transaksi disetujui.
    """,
    'author': 'Daffa Utomo',
    'category': 'Accounting/Accounting',
    'depends': ['account', 'mail'],
    'data': [
        'security/ir.model.access.csv',
        'data/sequence.xml',
        'views/cash_code_master_views.xml',
        'views/cash_transaction_views.xml',
        'views/menu.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
