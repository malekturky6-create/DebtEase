import os
import customtkinter as ctk
from tkinter import StringVar, filedialog, IntVar, messagebox
from tkcalendar import DateEntry
from datetime import datetime
from utils.export import format_currency
from utils.rtl import _

class AddDebtPage(ctk.CTkFrame):
    def __init__(self, parent, db, app):
        super().__init__(parent)
        self.db = db
        self.app = app
        self.image_path = ''
        self._build_ui()

    def _build_ui(self):
        ctk.CTkLabel(self, text=_('إضافة دين جديد'), font=ctk.CTkFont(size=24, weight='bold'), anchor='e').pack(pady=(20,8), padx=20, fill='x')
        form_frame = ctk.CTkFrame(self)
        form_frame.pack(fill='both', expand=True, padx=20, pady=10)
        self.title_var = StringVar()
        self.total_var = StringVar()
        self.paid_var = StringVar(value='0')
        self.date_var = StringVar(value=datetime.now().strftime('%Y-%m-%d'))
        self.category_var = StringVar(value='أقساط')
        self.seller_var = StringVar()
        self.phone_var = StringVar()
        self.priority_var = StringVar(value='متوسطة')
        self.freeze_var = IntVar(value=0)
        self.freeze_reason_var = StringVar()
        self.person_var = StringVar()
        self.months_var = StringVar(value='6')
        self.notes_var = StringVar()
        fields = [
            (_('اسم السلعة / الدين'), self.title_var),
            (_('المبلغ الكلي'), self.total_var),
            (_('المدفوع مقدماً'), self.paid_var),
            (_('البائع / المصدر'), self.seller_var),
            (_('هاتف البائع'), self.phone_var),
            (_('عدد الأشهر'), self.months_var),
            (_('السبب/ملاحظات'), self.notes_var),
            (_('اسم الشخص'), self.person_var),
            (_('سبب تجميد القسط'), self.freeze_reason_var)
        ]
        for i, (label, var) in enumerate(fields):
            ctk.CTkLabel(form_frame, text=label, anchor='e').grid(row=i, column=1, sticky='e', padx=8, pady=8)
            ctk.CTkEntry(form_frame, textvariable=var, justify='right').grid(row=i, column=0, sticky='ew', padx=8, pady=8)
        ctk.CTkLabel(form_frame, text=_('تاريخ الشراء'), anchor='e').grid(row=9, column=1, sticky='e', padx=8, pady=8)
        self.date_entry = DateEntry(form_frame, date_pattern='yyyy-mm-dd', justify='right')
        self.date_entry.set_date(datetime.now())
        self.date_entry.grid(row=9, column=0, sticky='ew', padx=8, pady=8)
        self.category_menu = ctk.CTkOptionMenu(form_frame, values=[_(v) for v in ['أقساط', 'قروض', 'بضاعة', 'شخصي']], variable=self.category_var)
        self.category_menu.grid(row=0, column=2, padx=8, pady=8)
        self.priority_menu = ctk.CTkOptionMenu(form_frame, values=[_(v) for v in ['عالية', 'متوسطة', 'منخفضة']], variable=self.priority_var)
        self.priority_menu.grid(row=1, column=2, padx=8, pady=8)
        self.freeze_checkbox = ctk.CTkCheckBox(form_frame, text=_('تجميد القسط'), variable=self.freeze_var)
        self.freeze_checkbox.grid(row=2, column=2, padx=8, pady=8)
        self.image_button = ctk.CTkButton(form_frame, text=_('إرفاق صورة'), command=self.select_image)
        self.image_button.grid(row=3, column=2, padx=8, pady=8)
        self.result_label = ctk.CTkLabel(form_frame, text=_('المبلغ الشهري المتوقع: 0 د.ع.'), anchor='e')
        self.result_label.grid(row=10, column=2, sticky='ew', padx=8, pady=8)
        self.calc_button = ctk.CTkButton(form_frame, text=_('احسب القسط'), command=self.calculate_installment)
        self.calc_button.grid(row=11, column=0, columnspan=2, pady=12)
        self.save_button = ctk.CTkButton(form_frame, text=_('حفظ الدين'), command=self.save_debt)
        self.save_button.grid(row=11, column=2, pady=12)
        form_frame.grid_columnconfigure(0, weight=1)
        form_frame.grid_columnconfigure(2, weight=1)

    def select_image(self):
        path = filedialog.askopenfilename(title='اختر صورة أو فاتورة', filetypes=[('Images', '*.png *.jpg *.jpeg *.bmp')])
        if path:
            self.image_path = path
            self.image_button.configure(text=_('تم اختيار الصورة'))

    def calculate_installment(self):
        try:
            total = float(self.total_var.get() or 0)
            paid = float(self.paid_var.get() or 0)
            months = max(1, int(self.months_var.get() or 1))
            remaining = max(0, total - paid)
            installment = remaining / months
            currency = self.db.get_setting('currency', 'IQD')
            self.result_label.configure(text=_(f'القسط الشهري: {format_currency(installment, currency)}'))
        except Exception:
            self.result_label.configure(text=_('الرجاء إدخال أرقام صحيحة.'))

    def save_debt(self):
        try:
            title = self.title_var.get().strip()
            total = float(self.total_var.get() or 0)
            paid = float(self.paid_var.get() or 0)
            date = self.date_entry.get_date().strftime('%Y-%m-%d')
            category = self.category_var.get()
            seller_name = self.seller_var.get().strip()
            seller_phone = self.phone_var.get().strip()
            priority = self.priority_var.get()
            freeze = self.freeze_var.get()
            freeze_reason = self.freeze_reason_var.get().strip()
            currency = self.db.get_setting('currency', 'IQD')
            person_name = self.person_var.get().strip()
            months = max(1, int(self.months_var.get() or 1))
            notes = self.notes_var.get().strip()
            if not title or total <= 0:
                messagebox.showerror(_('خطأ'), _('يجب إدخال عنوان ومبلغ صالح.'))
                return
            person_id = None
            if person_name:
                persons = self.db.get_persons()
                for person in persons:
                    if person['name'] == person_name:
                        person_id = person['id']
                        break
                if not person_id:
                    person_id = self.db.add_person(person_name)
            self.db.add_debt(title, total, paid, date, category, seller_name, seller_phone, priority, freeze, freeze_reason, currency, self.image_path, person_id, months, notes)
            messagebox.showinfo(_('نجاح'), _('تم حفظ الدين بنجاح.'))
            self._clear_form()
            self.app.show_page('home')
        except Exception as ex:
            messagebox.showerror(_('خطأ'), _(f'حدث خطأ أثناء حفظ الدين: {ex}'))

    def _clear_form(self):
        self.title_var.set('')
        self.total_var.set('')
        self.paid_var.set('0')
        self.seller_var.set('')
        self.phone_var.set('')
        self.months_var.set('6')
        self.freeze_var.set(0)
        self.freeze_reason_var.set('')
        self.person_var.set('')
        self.notes_var.set('')
        self.image_path = ''
        self.result_label.configure(text=_('المبلغ الشهري المتوقع: 0 د.ع.'))
