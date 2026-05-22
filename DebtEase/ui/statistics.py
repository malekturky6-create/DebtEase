import customtkinter as ctk
from customtkinter import CTkFrame, CTkLabel, CTkButton, CTkOptionMenu
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from utils.export import export_to_excel, export_to_pdf
import pandas as pd
from datetime import datetime
from utils.rtl import _

class StatisticsPage(CTkFrame):
    def __init__(self, parent, db, app):
        super().__init__(parent)
        self.db = db
        self.current_year = datetime.now().year
        self.current_month = datetime.now().month
        self._build_ui()

    def _build_ui(self):
        CTkLabel(self, text=_('الإحصاءات والتقارير'), font=ctk.CTkFont(size=24, weight='bold'), anchor='e').pack(pady=(20,8), padx=20, fill='x')
        control_frame = CTkFrame(self)
        control_frame.pack(fill='x', padx=20, pady=(0,8))
        months = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
        self.month_menu = CTkOptionMenu(control_frame, values=months, command=self.on_period_change)
        self.month_menu.set(months[self.current_month - 1])
        self.month_menu.pack(side='right', padx=8)
        self.year_menu = CTkOptionMenu(control_frame, values=[str(self.current_year - 1), str(self.current_year), str(self.current_year + 1)], command=self.on_period_change)
        self.year_menu.set(str(self.current_year))
        self.year_menu.pack(side='right', padx=8)
        self.stats_frame = CTkFrame(self)
        self.stats_frame.pack(fill='both', expand=True, padx=20, pady=10)
        self.figure = Figure(figsize=(6, 4), dpi=100)
        self.ax = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, master=self.stats_frame)
        self.canvas.get_tk_widget().pack(fill='both', expand=True)
        button_frame = CTkFrame(self)
        button_frame.pack(fill='x', padx=20, pady=8)
        CTkButton(button_frame, text='تصدير Excel', command=self.export_excel).pack(side='right', padx=8)
        CTkButton(button_frame, text='تصدير PDF', command=self.export_pdf).pack(side='right', padx=8)

    def on_period_change(self, value):
        self.refresh()

    def refresh(self):
        self.ax.clear()
        debts = self.db.get_debts()
        categories = {}
        for debt in debts:
            cat = debt['category'] or 'بدون فئة'
            categories[cat] = categories.get(cat, 0) + debt['total']
        if categories:
            labels = list(categories.keys())
            values = list(categories.values())
            self.ax.pie(values, labels=labels, autopct='%1.1f%%', textprops={'fontname': 'Tahoma', 'fontsize': 10})
            self.ax.set_title(_('توزيع الديون حسب الفئة'))
        else:
            self.ax.text(0.5, 0.5, _('لا توجد بيانات'), ha='center', va='center')
        self.canvas.draw()

    def export_excel(self):
        debts = self.db.get_debts()
        df = pd.DataFrame([dict(d) for d in debts])
        export_to_excel(df, 'DebtEase_report_debts.xlsx')

    def export_pdf(self):
        debts = self.db.get_debts()
        df = pd.DataFrame([dict(d) for d in debts])
        export_to_pdf(df, 'DebtEase_report_debts.pdf')
