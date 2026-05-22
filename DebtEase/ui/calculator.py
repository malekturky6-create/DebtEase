import customtkinter as ctk
from tkinter import StringVar
from customtkinter import CTkFrame, CTkLabel, CTkEntry, CTkButton
from utils.rtl import _

class CalculatorPage(CTkFrame):
    def __init__(self, parent, db, app):
        super().__init__(parent)
        self.db = db
        self.app = app
        self._build_ui()

    def _build_ui(self):
        CTkLabel(self, text=_('الحاسبة المدمجة'), font=ctk.CTkFont(size=24, weight='bold'), anchor='e').pack(pady=(20,8), padx=20, fill='x')
        calc_frame = CTkFrame(self)
        calc_frame.pack(fill='both', expand=True, padx=20, pady=10)
        self.input_var = StringVar()
        self.result_var = StringVar()
        CTkLabel(calc_frame, text=_('الحساب العادي'), anchor='e').grid(row=0, column=0, padx=8, pady=8, sticky='e')
        CTkEntry(calc_frame, textvariable=self.input_var, justify='right').grid(row=0, column=1, padx=8, pady=8, sticky='ew')
        CTkButton(calc_frame, text=_('احسب'), command=self.calculate).grid(row=0, column=2, padx=8, pady=8)
        CTkLabel(calc_frame, text=_('النتيجة'), anchor='e').grid(row=1, column=0, padx=8, pady=8, sticky='e')
        CTkEntry(calc_frame, textvariable=self.result_var, justify='right', state='readonly').grid(row=1, column=1, padx=8, pady=8, sticky='ew')
        CTkButton(calc_frame, text=_('انسخ للمبلغ'), command=self.copy_to_amount).grid(row=1, column=2, padx=8, pady=8)
        ctk.CTkFrame(calc_frame, height=1, fg_color='#6f6f6f').grid(row=2, column=0, columnspan=3, sticky='ew', pady=12)
        self.principal_var = StringVar()
        self.rate_var = StringVar()
        self.periods_var = StringVar()
        CTkLabel(calc_frame, text=_('حاسبة الأقساط'), anchor='e').grid(row=3, column=0, padx=8, pady=8, sticky='e')
        CTkEntry(calc_frame, textvariable=self.principal_var, placeholder_text=_('المبلغ الكلي'), justify='right').grid(row=3, column=1, padx=8, pady=8, sticky='ew')
        CTkLabel(calc_frame, text=_('المدة بالشهور'), anchor='e').grid(row=4, column=0, padx=8, pady=8, sticky='e')
        CTkEntry(calc_frame, textvariable=self.periods_var, justify='right').grid(row=4, column=1, padx=8, pady=8, sticky='ew')
        CTkLabel(calc_frame, text=_('الفائدة السنوية %'), anchor='e').grid(row=5, column=0, padx=8, pady=8, sticky='e')
        CTkEntry(calc_frame, textvariable=self.rate_var, justify='right').grid(row=5, column=1, padx=8, pady=8, sticky='ew')
        CTkButton(calc_frame, text=_('احسب القسط'), command=self.calculate_installment).grid(row=5, column=2, padx=8, pady=8)
        self.installment_result = StringVar()
        CTkLabel(calc_frame, text=_('قيمة القسط'), anchor='e').grid(row=6, column=0, padx=8, pady=8, sticky='e')
        CTkEntry(calc_frame, textvariable=self.installment_result, justify='right', state='readonly').grid(row=6, column=1, padx=8, pady=8, sticky='ew')
        ctk.CTkFrame(calc_frame, height=1, fg_color='#6f6f6f').grid(row=7, column=0, columnspan=3, sticky='ew', pady=12)
        self.amount_var = StringVar()
        self.rate_conv_var = StringVar()
        self.fx_result = StringVar()
        CTkLabel(calc_frame, text=_('تحويل العملات'), anchor='e').grid(row=8, column=0, padx=8, pady=8, sticky='e')
        CTkEntry(calc_frame, textvariable=self.amount_var, placeholder_text=_('المبلغ'), justify='right').grid(row=8, column=1, padx=8, pady=8, sticky='ew')
        CTkLabel(calc_frame, text=_('سعر الصرف'), anchor='e').grid(row=9, column=0, padx=8, pady=8, sticky='e')
        CTkEntry(calc_frame, textvariable=self.rate_conv_var, placeholder_text=_('مثلاً 0.00022'), justify='right').grid(row=9, column=1, padx=8, pady=8, sticky='ew')
        CTkButton(calc_frame, text=_('تحويل'), command=self.convert_currency).grid(row=9, column=2, padx=8, pady=8)
        CTkLabel(calc_frame, text=_('النتيجة'), anchor='e').grid(row=10, column=0, padx=8, pady=8, sticky='e')
        CTkEntry(calc_frame, textvariable=self.fx_result, justify='right', state='readonly').grid(row=10, column=1, padx=8, pady=8, sticky='ew')
        calc_frame.grid_columnconfigure(1, weight=1)

    def calculate(self):
        try:
            expression = self.input_var.get()
            result = eval(expression, {}, {})
            self.result_var.set(str(result))
        except Exception:
            self.result_var.set('خطأ في العملية')

    def calculate_installment(self):
        try:
            principal = float(self.principal_var.get() or 0)
            months = int(self.periods_var.get() or 1)
            rate = float(self.rate_var.get() or 0) / 100
            monthly_rate = rate / 12
            if monthly_rate > 0:
                installment = principal * (monthly_rate * (1 + monthly_rate) ** months) / ((1 + monthly_rate) ** months - 1)
            else:
                installment = principal / months
            self.installment_result.set(f'{round(installment,2)}')
        except Exception:
            self.installment_result.set('خطأ في البيانات')

    def convert_currency(self):
        try:
            amount = float(self.amount_var.get() or 0)
            rate = float(self.rate_conv_var.get() or 1)
            self.fx_result.set(str(round(amount * rate, 2)))
        except Exception:
            self.fx_result.set('خطأ')

    def copy_to_amount(self):
        if hasattr(self.app.pages.get('add_debt'), 'total_var'):
            self.app.pages['add_debt'].total_var.set(self.result_var.get())
