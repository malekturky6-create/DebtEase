import customtkinter as ctk
from customtkinter import CTkFrame, CTkLabel, CTkButton
from tkcalendar import Calendar
from datetime import datetime
from utils.rtl import _

class CalendarPage(CTkFrame):
    def __init__(self, parent, db, app):
        super().__init__(parent)
        self.db = db
        self._build_ui()

    def _build_ui(self):
        CTkLabel(self, text=_('التقويم الشهري'), font=ctk.CTkFont(size=24, weight='bold'), anchor='e').pack(pady=(20,8), padx=20, fill='x')
        self.calendar_frame = CTkFrame(self)
        self.calendar_frame.pack(fill='both', expand=True, padx=20, pady=10)
        self.calendar = Calendar(self.calendar_frame, locale='ar_SA', date_pattern='yyyy-mm-dd')
        self.calendar.pack(side='left', fill='both', expand=True, padx=(0,10))
        right_panel = CTkFrame(self.calendar_frame)
        right_panel.pack(side='right', fill='y', padx=(10,0), pady=10)
        self.legend = CTkFrame(right_panel)
        self.legend.pack(fill='x', pady=10)
        for text, color in [(_('مدفوع'), 'green'), (_('متأخر'), 'red'), (_('قادم'), 'yellow')]:
            item = CTkFrame(self.legend, fg_color=color, corner_radius=10)
            item.pack(pady=6, padx=6, fill='x')
            CTkLabel(item, text=text, anchor='e', text_color='black').pack(padx=8, pady=8)
        CTkLabel(right_panel, text=_('تفاصيل اليوم المحدد'), anchor='e').pack(pady=(10,4), padx=8, fill='x')
        self.details_frame = CTkFrame(right_panel)
        self.details_frame.pack(fill='both', expand=True, padx=8, pady=8)
        CTkButton(right_panel, text=_('تحديث التقويم'), command=self.refresh).pack(pady=8, padx=8, fill='x')
        self.calendar.bind('<<CalendarSelected>>', lambda e: self.show_selected_day())

    def refresh(self):
        self.calendar.calevent_remove('all')
        installments = self.db.get_installments()
        today = datetime.now().date()
        for item in installments:
            due = datetime.strptime(item['due_date'], '%Y-%m-%d').date()
            if item['paid']:
                tag = 'paid'
            elif due < today:
                tag = 'late'
            else:
                tag = 'upcoming'
            self.calendar.calevent_create(item['due_date'], f"{item['title']} {item['amount']}", tag)
        self.calendar.tag_config('paid', background='green', foreground='white')
        self.calendar.tag_config('late', background='red', foreground='white')
        self.calendar.tag_config('upcoming', background='yellow', foreground='black')
        self.show_selected_day()

    def show_selected_day(self):
        for widget in self.details_frame.winfo_children():
            widget.destroy()
        selected_date = self.calendar.selection_get()
        if not selected_date:
            return
        installments = [item for item in self.db.get_installments() if item['due_date'] == selected_date.strftime('%Y-%m-%d')]
        if not installments:
            CTkLabel(self.details_frame, text=_('لا توجد أقساط في هذا اليوم.'), anchor='e').pack(fill='x', padx=8, pady=4)
            return
        for item in installments:
            status = _('✅ مدفوع') if item['paid'] else _('⏳ لم يُسدَّد')
            CTkLabel(self.details_frame, text=f"{item['title']} - {item['amount']} - {status}", anchor='e').pack(fill='x', padx=8, pady=4)
