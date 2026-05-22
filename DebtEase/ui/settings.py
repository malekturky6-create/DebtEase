import customtkinter as ctk
from tkinter import StringVar, IntVar, messagebox
from utils.backup import export_database, import_database
from utils.rtl import _

class SettingsPage(ctk.CTkFrame):
    def __init__(self, parent, db, app):
        super().__init__(parent)
        self.db = db
        self.app = app
        self._build_ui()

    def _build_ui(self):
        ctk.CTkLabel(self, text=_('الإعدادات'), font=ctk.CTkFont(size=24, weight='bold'), anchor='e').pack(pady=(20,8), padx=20, fill='x')
        frame = ctk.CTkFrame(self)
        frame.pack(fill='both', expand=True, padx=20, pady=10)
        self.language_var = StringVar(value=self.db.get_setting('language', 'ar'))
        self.currency_var = StringVar(value=self.db.get_setting('currency', 'IQD'))
        self.theme_var = StringVar(value=self.db.get_setting('theme', 'dark'))
        self.hide_var = IntVar(value=int(self.db.get_setting('hide_amounts', '0')))
        self.auto_backup_var = IntVar(value=int(self.db.get_setting('auto_backup', '1')))
        self.notify_time_var = StringVar(value=self.db.get_setting('notify_time', '20:00'))
        self.password_var = StringVar(value=self.db.get_setting('password', ''))
        self.gemini_var = StringVar(value=self.db.get_setting('gemini_api_key', ''))
        self.monthly_income_var = StringVar(value=self.db.get_setting('monthly_income', '0'))
        self.warning_ratio_var = StringVar(value=self.db.get_setting('warning_ratio', '80'))
        self.date_format_var = StringVar(value=self.db.get_setting('date_format', '%d/%m/%Y'))

        ctk.CTkLabel(frame, text=_('اللغة'), anchor='e').grid(row=0, column=1, sticky='e', padx=8, pady=8)
        ctk.CTkOptionMenu(frame, values=['ar', 'en', 'fr', 'de', 'es'], variable=self.language_var).grid(row=0, column=0, sticky='ew', padx=8, pady=8)
        ctk.CTkLabel(frame, text=_('العملة'), anchor='e').grid(row=1, column=1, sticky='e', padx=8, pady=8)
        ctk.CTkEntry(frame, textvariable=self.currency_var, justify='right').grid(row=1, column=0, sticky='ew', padx=8, pady=8)
        ctk.CTkLabel(frame, text=_('الوضع الظاهر'), anchor='e').grid(row=2, column=1, sticky='e', padx=8, pady=8)
        ctk.CTkOptionMenu(frame, values=['dark', 'light'], variable=self.theme_var).grid(row=2, column=0, sticky='ew', padx=8, pady=8)
        ctk.CTkCheckBox(frame, text=_('إخفاء المبالغ'), variable=self.hide_var).grid(row=3, column=0, columnspan=2, sticky='w', padx=8, pady=8)
        ctk.CTkCheckBox(frame, text=_('النسخ الاحتياطي التلقائي'), variable=self.auto_backup_var).grid(row=4, column=0, columnspan=2, sticky='w', padx=8, pady=8)
        ctk.CTkLabel(frame, text=_('وقت النسخ الاحتياطي (HH:MM)'), anchor='e').grid(row=5, column=1, sticky='e', padx=8, pady=8)
        ctk.CTkEntry(frame, textvariable=self.notify_time_var, justify='right').grid(row=5, column=0, sticky='ew', padx=8, pady=8)
        ctk.CTkLabel(frame, text=_('كلمة المرور لقفل البرنامج'), anchor='e').grid(row=6, column=1, sticky='e', padx=8, pady=8)
        ctk.CTkEntry(frame, textvariable=self.password_var, show='*', justify='right').grid(row=6, column=0, sticky='ew', padx=8, pady=8)
        ctk.CTkLabel(frame, text=_('مفتاح AI'), anchor='e').grid(row=7, column=1, sticky='e', padx=8, pady=8)
        ctk.CTkEntry(frame, textvariable=self.gemini_var, justify='right').grid(row=7, column=0, sticky='ew', padx=8, pady=8)
        ctk.CTkLabel(frame, text=_('الدخل الشهري'), anchor='e').grid(row=8, column=1, sticky='e', padx=8, pady=8)
        ctk.CTkEntry(frame, textvariable=self.monthly_income_var, justify='right').grid(row=8, column=0, sticky='ew', padx=8, pady=8)
        ctk.CTkLabel(frame, text=_('نسبة التحذير (%)'), anchor='e').grid(row=9, column=1, sticky='e', padx=8, pady=8)
        ctk.CTkEntry(frame, textvariable=self.warning_ratio_var, justify='right').grid(row=9, column=0, sticky='ew', padx=8, pady=8)
        ctk.CTkLabel(frame, text=_('تنسيق التاريخ'), anchor='e').grid(row=10, column=1, sticky='e', padx=8, pady=8)
        ctk.CTkEntry(frame, textvariable=self.date_format_var, justify='right').grid(row=10, column=0, sticky='ew', padx=8, pady=8)

        ctk.CTkButton(frame, text=_('حفظ الإعدادات'), command=self.save_settings).grid(row=11, column=0, columnspan=2, pady=12)
        ctk.CTkButton(frame, text=_('تصدير قاعدة البيانات'), command=self.export_db).grid(row=12, column=0, padx=8, pady=8)
        ctk.CTkButton(frame, text=_('استيراد قاعدة بيانات'), command=self.import_db).grid(row=12, column=1, padx=8, pady=8)
        frame.grid_columnconfigure(0, weight=1)

    def refresh(self):
        self.language_var.set(self.db.get_setting('language', 'ar'))
        self.currency_var.set(self.db.get_setting('currency', 'IQD'))
        self.theme_var.set(self.db.get_setting('theme', 'dark'))
        self.hide_var.set(int(self.db.get_setting('hide_amounts', '0')))
        self.auto_backup_var.set(int(self.db.get_setting('auto_backup', '1')))
        self.notify_time_var.set(self.db.get_setting('notify_time', '20:00'))
        self.password_var.set(self.db.get_setting('password', ''))
        self.gemini_var.set(self.db.get_setting('gemini_api_key', ''))
        self.monthly_income_var.set(self.db.get_setting('monthly_income', '0'))
        self.warning_ratio_var.set(self.db.get_setting('warning_ratio', '80'))
        self.date_format_var.set(self.db.get_setting('date_format', '%d/%m/%Y'))

    def save_settings(self):
        self.db.set_setting('language', self.language_var.get())
        self.db.set_setting('currency', self.currency_var.get())
        self.db.set_setting('theme', self.theme_var.get())
        self.db.set_setting('hide_amounts', self.hide_var.get())
        self.db.set_setting('auto_backup', self.auto_backup_var.get())
        self.db.set_setting('notify_time', self.notify_time_var.get())
        self.db.set_setting('password', self.password_var.get())
        self.db.set_setting('gemini_api_key', self.gemini_var.get())
        self.db.set_setting('monthly_income', self.monthly_income_var.get())
        self.db.set_setting('warning_ratio', self.warning_ratio_var.get())
        self.db.set_setting('date_format', self.date_format_var.get())
        ctk.set_appearance_mode(self.theme_var.get())
        messagebox.showinfo(_('تم'), _('تم حفظ الإعدادات بنجاح.'))

    def export_db(self):
        export_database(self.db.db_path, None)

    def import_db(self):
        import_database(self.db.db_path, None)
