import os
import customtkinter as ctk
import arabic_reshaper
from bidi.algorithm import get_display
from tkinter import simpledialog, messagebox
from database import Database
from ui.home import HomePage
from ui.add_debt import AddDebtPage
from ui.installments import InstallmentsPage
from ui.persons import PersonsPage
from ui.calendar_view import CalendarPage
from ui.calculator import CalculatorPage
from ui.statistics import StatisticsPage
from ui.ai_assistant import AIAssistantPage
from ui.settings import SettingsPage
from utils.notifications import schedule_daily_backup
from utils.backup import export_database

APP_TITLE = "DebtEase"
BACKUP_FOLDER = os.path.join(os.path.dirname(__file__), 'backups')

def _(text):
    return get_display(arabic_reshaper.reshape(text))

class DebtEaseApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1200x760")
        self.minsize(1000, 700)
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.db = Database()
        theme = self.db.get_setting('theme', 'dark')
        ctk.set_appearance_mode(theme)
        ctk.set_default_color_theme('dark-blue')
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar.pack(side='right', fill='y')
        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.pack(side='left', fill='both', expand=True)
        self._create_sidebar()
        self.pages = {}
        self._create_pages()
        self._ensure_backup_folder()
        self._ask_password_if_needed()
        self._schedule_daily_backup()
        self.show_page('home')

    def _ensure_backup_folder(self):
        if not os.path.exists(BACKUP_FOLDER):
            os.makedirs(BACKUP_FOLDER, exist_ok=True)

    def _ask_password_if_needed(self):
        password = self.db.get_setting('password', '')
        if password:
            attempts = 3
            while attempts > 0:
                answer = simpledialog.askstring(_('قفل البرنامج'), _('أدخل كلمة المرور:'), show='*', parent=self)
                if answer is None:
                    self.destroy()
                    return
                if answer == password:
                    return
                attempts -= 1
            messagebox.showerror(_('خطأ'), _('كلمة المرور غير صحيحة. سيتم إغلاق التطبيق.'))
            self.destroy()

    def _schedule_daily_backup(self):
        if self.db.get_setting('auto_backup', '1') != '1':
            return
        notify_time = self.db.get_setting('notify_time', '20:00')
        try:
            hour, minute = [int(x) for x in notify_time.split(':')]
        except Exception:
            hour, minute = 20, 0
        schedule_daily_backup(lambda: self._run_backup(hour, minute), hour, minute)

    def _run_backup(self, hour, minute):
        backup_name = f"backup_{hour:02d}{minute:02d}_{self._format_date_for_filename()}.db"
        backup_path = os.path.join(BACKUP_FOLDER, backup_name)
        export_database(self.db.db_path, backup_path)

    def _format_date_for_filename(self):
        from datetime import datetime
        return datetime.now().strftime('%Y%m%d_%H%M')

    def _create_sidebar(self):
        ctk.CTkLabel(self.sidebar, text=APP_TITLE, font=ctk.CTkFont(size=22, weight='bold'), anchor='e').pack(pady=(20, 10), padx=12, fill='x')
        labels = ['الرئيسية', 'إضافة دين', 'الأقساط', 'الأشخاص', 'التقويم', 'الحاسبة', 'الإحصاءات', 'المساعد AI', 'الإعدادات']
        pages = ['home', 'add_debt', 'installments', 'persons', 'calendar', 'calculator', 'statistics', 'ai', 'settings']
        buttons = [(_(label), page) for label, page in zip(labels, pages)]
        for text, page in buttons:
            btn = ctk.CTkButton(self.sidebar, text=text, command=lambda p=page: self.show_page(p), anchor='e')
            btn.pack(pady=6, padx=12, fill='x')
        self.theme_button = ctk.CTkButton(self.sidebar, text=_('تبديل الوضع'), command=self.toggle_theme)
        self.theme_button.pack(side='bottom', pady=12, padx=12, fill='x')

    def _create_pages(self):
        self.pages['home'] = HomePage(self.main_frame, self.db, self)
        self.pages['add_debt'] = AddDebtPage(self.main_frame, self.db, self)
        self.pages['installments'] = InstallmentsPage(self.main_frame, self.db, self)
        self.pages['persons'] = PersonsPage(self.main_frame, self.db, self)
        self.pages['calendar'] = CalendarPage(self.main_frame, self.db, self)
        self.pages['calculator'] = CalculatorPage(self.main_frame, self.db, self)
        self.pages['statistics'] = StatisticsPage(self.main_frame, self.db, self)
        self.pages['ai'] = AIAssistantPage(self.main_frame, self.db, self)
        self.pages['settings'] = SettingsPage(self.main_frame, self.db, self)
        for page in self.pages.values():
            page.place(relx=0, rely=0, relwidth=1, relheight=1)

    def show_page(self, page_key):
        page = self.pages.get(page_key)
        if page:
            page.lift()
            if hasattr(page, 'refresh'):
                page.refresh()

    def toggle_theme(self):
        current = ctk.get_appearance_mode()
        new = 'light' if current == 'dark' else 'dark'
        ctk.set_appearance_mode(new)
        self.db.set_setting('theme', new)

    def on_close(self):
        self.db.close()
        self.destroy()

if __name__ == '__main__':
    app = DebtEaseApp()
    app.mainloop()
