import customtkinter as ctk
from customtkinter import CTkFrame, CTkLabel, CTkButton
from utils.export import format_currency
from utils.rtl import _

class InstallmentsPage(CTkFrame):
    def __init__(self, parent, db, app):
        super().__init__(parent)
        self.db = db
        self.app = app
        self._build_ui()

    def _format(self, amount):
        if self.db.get_setting('hide_amounts', '0') == '1':
            return '***'
        return format_currency(amount, self.db.get_setting('currency'))

    def _build_ui(self):
        CTkLabel(self, text=_('جدول الأقساط'), font=ctk.CTkFont(size=24, weight='bold'), anchor='e', justify='right').pack(pady=(20,8), padx=20, fill='x')
        self.table_frame = ctk.CTkScrollableFrame(self, corner_radius=12)
        self.table_frame.pack(fill='both', expand=True, padx=20, pady=10)

    def refresh(self):
        for widget in self.table_frame.winfo_children():
            widget.destroy()
        installments = self.db.get_installments()
        if not installments:
            CTkLabel(self.table_frame, text=_('لا توجد أقساط حتى الآن.'), anchor='e', justify='right').pack(fill='x', padx=8, pady=10)
            return
        for item in installments:
            frame = CTkFrame(self.table_frame, corner_radius=12, fg_color='#2d2d2d')
            frame.pack(fill='x', pady=6, padx=6)
            status = _('✅ تم السداد') if item['paid'] else _('⏳ لم يُسدَّد')
            CTkLabel(frame, text=f"{item['title']} - {item['due_date']} - {status}", anchor='e', justify='right').pack(fill='x', padx=8, pady=(10,3))
            CTkLabel(frame, text=f"{_('المبلغ')}: {self._format(item['amount'])}", anchor='e', justify='right').pack(fill='x', padx=8, pady=(0,8))
            if not item['paid']:
                CTkButton(frame, text=_('سدد القسط'), command=lambda iid=item['id']: self.pay_installment(iid)).pack(pady=(0,10), padx=8, anchor='e')

    def pay_installment(self, installment_id):
        self.db.mark_installment_paid(installment_id)
        self.refresh()
