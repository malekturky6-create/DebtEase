import customtkinter as ctk
from customtkinter import CTkFrame, CTkLabel
from utils.export import format_currency
from utils.rtl import _

class PersonsPage(CTkFrame):
    def __init__(self, parent, db, app):
        super().__init__(parent)
        self.db = db
        self._build_ui()

    def _format(self, amount):
        if self.db.get_setting('hide_amounts', '0') == '1':
            return '***'
        return format_currency(amount, self.db.get_setting('currency'))

    def _build_ui(self):
        CTkLabel(self, text=_('إدارة الأشخاص'), font=ctk.CTkFont(size=24, weight='bold'), anchor='e').pack(pady=(20,8), padx=20, fill='x')
        self.content_frame = CTkFrame(self)
        self.content_frame.pack(fill='both', expand=True, padx=20, pady=10)

    def refresh(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        persons = self.db.get_person_balances()
        if not persons:
            CTkLabel(self.content_frame, text=_('لا يوجد أشخاص حتى الآن.'), anchor='e').pack(fill='x', padx=8, pady=8)
            return
        for person in persons:
            frame = CTkFrame(self.content_frame, corner_radius=12, fg_color='#2d2d2d')
            frame.pack(fill='x', pady=6, padx=6)
            total = person['total_debt'] or 0
            paid = person['total_paid'] or 0
            remaining = max(0, total - paid)
            net = total - paid
            CTkLabel(frame, text=f"{person['name']} - هاتف: {person['phone'] or '-'}", anchor='e').pack(fill='x', padx=8, pady=(10,3))
            CTkLabel(frame, text=f"{_('الديون الكلية')}: {self._format(total)} - {_('المدفوع')}: {self._format(paid)} - {_('المتبقي')}: {self._format(remaining)}", anchor='e').pack(fill='x', padx=8, pady=(0,4))
            CTkLabel(frame, text=f"{_('صافي الحساب مع هذا الشخص')}: {self._format(net)}", anchor='e', text_color='#d1d1d1').pack(fill='x', padx=8, pady=(0,10))
