import customtkinter as ctk
from tkinter import StringVar
from customtkinter import CTkFrame, CTkLabel, CTkEntry, CTkButton
from utils.export import format_currency
from utils.rtl import _

class HomePage(CTkFrame):
    def __init__(self, parent, db, app):
        super().__init__(parent)
        self.db = db
        self.app = app
        self.search_var = StringVar()
        self._build_ui()

    def _build_ui(self):
        CTkLabel(self, text=_('الرئيسية'), font=ctk.CTkFont(size=24, weight='bold'), anchor='e').pack(pady=(20, 8), padx=20, fill='x')
        top_frame = CTkFrame(self)
        top_frame.pack(fill='x', padx=20, pady=10)
        self.total_label = CTkLabel(top_frame, text=_('إجمالي الديون: 0 د.ع.'), anchor='e')
        self.total_label.grid(row=0, column=0, sticky='e', padx=8, pady=8)
        self.paid_label = CTkLabel(top_frame, text=_('المدفوع: 0 د.ع.'), anchor='e')
        self.paid_label.grid(row=1, column=0, sticky='e', padx=8, pady=8)
        self.remaining_label = CTkLabel(top_frame, text=_('المتبقي: 0 د.ع.'), anchor='e')
        self.remaining_label.grid(row=2, column=0, sticky='e', padx=8, pady=8)
        search_frame = CTkFrame(self)
        search_frame.pack(fill='x', padx=20, pady=10)
        CTkLabel(search_frame, text=_('بحث سريع:'), anchor='e').grid(row=0, column=2, padx=4)
        CTkEntry(search_frame, textvariable=self.search_var, placeholder_text=_('بحث بالعنوان أو الشخص أو الفئة'), justify='right').grid(row=0, column=1, sticky='ew', padx=4)
        CTkButton(search_frame, text=_('بحث'), command=self.refresh).grid(row=0, column=0, padx=4)
        search_frame.grid_columnconfigure(1, weight=1)
        self.list_frame = ctk.CTkScrollableFrame(self, corner_radius=12)
        self.list_frame.pack(fill='both', expand=True, padx=20, pady=10)
        self.upcoming_frame = CTkFrame(self)
        self.upcoming_frame.pack(fill='x', padx=20, pady=10)
        CTkLabel(self.upcoming_frame, text=_('الأقساط القادمة خلال الأسبوع'), font=ctk.CTkFont(size=18, weight='bold'), anchor='e').pack(anchor='e', pady=(0,8))
        self.upcoming_list = CTkFrame(self.upcoming_frame)
        self.upcoming_list.pack(fill='x')

    def _format_value(self, amount, currency):
        hide_amounts = self.db.get_setting('hide_amounts', '0') == '1'
        if hide_amounts:
            return '***'
        return format_currency(amount, currency)

    def refresh(self):
        totals = self.db.get_totals()
        total = totals['total'] if totals and totals['total'] else 0
        paid = totals['paid'] if totals and totals['paid'] else 0
        remaining = totals['remaining'] if totals and totals['remaining'] else 0
        currency = self.db.get_setting('currency', 'IQD')
        self.total_label.configure(text=f'إجمالي الديون: {self._format_value(total, currency)}')
        self.paid_label.configure(text=f'المدفوع: {self._format_value(paid, currency)}')
        self.remaining_label.configure(text=f'المتبقي: {self._format_value(remaining, currency)}')
        for widget in self.list_frame.winfo_children():
            widget.destroy()
        debts = self.db.get_debts(self.search_var.get())
        for debt in debts:
            frame = CTkFrame(self.list_frame, corner_radius=12, fg_color='#2d2d2d')
            frame.pack(fill='x', pady=6, padx=6)
            title = debt['title']
            status = 'متجمد' if debt['freeze'] else debt['status']
            person = debt['person_name'] or 'بدون شخص'
            due = float(debt['total']) - float(debt['paid'])
            label = CTkLabel(frame, text=f"{title} / {person} / {debt['category']} / {status}", anchor='e')
            label.pack(fill='x', padx=8, pady=(10,3))
            CTkLabel(frame, text=f"الكلي: {self._format_value(debt['total'], debt['currency'])} - مدفوع: {self._format_value(debt['paid'], debt['currency'])} - المتبقي: {self._format_value(due, debt['currency'])}", anchor='e', text_color='#d1d1d1').pack(fill='x', padx=8, pady=(0,10))
        for widget in self.upcoming_list.winfo_children():
            widget.destroy()
        upcoming = self.db.get_weekly_installments()
        if not upcoming:
            CTkLabel(self.upcoming_list, text=_('لا توجد أقساط قادمة خلال الأيام القادمة.'), anchor='e').pack(fill='x', padx=8, pady=4)
        for item in upcoming:
            status = '⏳ لم يُسدَّد' if not item['paid'] else '✅ تم الدفع'
            CTkLabel(self.upcoming_list, text=f"{item['due_date']} - {item['title']} - {self._format_value(item['amount'], item.get('currency') or self.db.get_setting('currency'))} - {status}", anchor='e').pack(fill='x', padx=8, pady=3)
