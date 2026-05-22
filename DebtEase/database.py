import sqlite3
from datetime import datetime, timedelta
import os

DB_FILE = os.path.join(os.path.dirname(__file__), "debt_ease.db")

class Database:
    def __init__(self, db_path=None):
        self.db_path = db_path or DB_FILE
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._create_tables()

    def _create_tables(self):
        c = self.conn.cursor()
        c.execute("""
        CREATE TABLE IF NOT EXISTS persons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT,
            type TEXT DEFAULT 'شخصي',
            notes TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """)
        c.execute("""
        CREATE TABLE IF NOT EXISTS debts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            total REAL NOT NULL,
            paid REAL NOT NULL DEFAULT 0,
            date TEXT NOT NULL,
            category TEXT,
            seller_name TEXT,
            seller_phone TEXT,
            priority TEXT DEFAULT 'متوسطة',
            freeze INTEGER DEFAULT 0,
            freeze_reason TEXT,
            currency TEXT DEFAULT 'IQD',
            image_path TEXT,
            person_id INTEGER,
            months INTEGER DEFAULT 1,
            status TEXT DEFAULT 'قيد السداد',
            notes TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(person_id) REFERENCES persons(id)
        )
        """)
        c.execute("""
        CREATE TABLE IF NOT EXISTS installments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            debt_id INTEGER NOT NULL,
            due_date TEXT NOT NULL,
            amount REAL NOT NULL,
            paid INTEGER DEFAULT 0,
            paid_date TEXT,
            note TEXT,
            FOREIGN KEY(debt_id) REFERENCES debts(id)
        )
        """)
        c.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT
        )
        """)
        c.execute("""
        CREATE TABLE IF NOT EXISTS backups (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            path TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """)
        self.conn.commit()
        self._create_default_settings()

    def _create_default_settings(self):
        defaults = {
            'language': 'ar',
            'currency': 'IQD',
            'theme': 'dark',
            'font_size': '14',
            'notify_time': '20:00',
            'hide_amounts': '0',
            'auto_backup': '1',
            'monthly_income': '0',
            'warning_ratio': '80',
            'gemini_api_key': '',
            'date_format': '%d/%m/%Y',
            'number_format': '###,###.##',
            'password': ''
        }
        c = self.conn.cursor()
        for key, value in defaults.items():
            c.execute("INSERT OR IGNORE INTO settings(key, value) VALUES (?, ?)", (key, value))
        self.conn.commit()

    def get_setting(self, key, default=''):
        c = self.conn.cursor()
        c.execute("SELECT value FROM settings WHERE key = ?", (key,))
        row = c.fetchone()
        return row['value'] if row else default

    def set_setting(self, key, value):
        c = self.conn.cursor()
        c.execute("INSERT OR REPLACE INTO settings(key, value) VALUES (?, ?)", (key, str(value)))
        self.conn.commit()

    def add_person(self, name, phone='', type='شخصي', notes=''):
        c = self.conn.cursor()
        c.execute("INSERT INTO persons(name, phone, type, notes) VALUES (?, ?, ?, ?)", (name, phone, type, notes))
        self.conn.commit()
        return c.lastrowid

    def get_persons(self):
        c = self.conn.cursor()
        c.execute("SELECT * FROM persons ORDER BY name COLLATE NOCASE")
        return c.fetchall()

    def get_person_totals(self):
        c = self.conn.cursor()
        c.execute("SELECT p.*, SUM(d.total) AS total_debt, SUM(d.paid) AS total_paid FROM persons p LEFT JOIN debts d ON p.id = d.person_id GROUP BY p.id")
        return c.fetchall()

    def add_debt(self, title, total, paid, date, category, seller_name, seller_phone, priority, freeze, freeze_reason, currency, image_path, person_id, months, notes=''):
        c = self.conn.cursor()
        c.execute(
            "INSERT INTO debts(title, total, paid, date, category, seller_name, seller_phone, priority, freeze, freeze_reason, currency, image_path, person_id, months, notes) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (title, total, paid, date, category, seller_name, seller_phone, priority, int(freeze), freeze_reason, currency, image_path, person_id, months, notes)
        )
        debt_id = c.lastrowid
        self.conn.commit()
        self._create_installments_for_debt(debt_id)
        return debt_id

    def update_debt_paid(self, debt_id, paid):
        c = self.conn.cursor()
        c.execute("UPDATE debts SET paid = ? WHERE id = ?", (paid, debt_id))
        self.conn.commit()

    def get_debts(self, search=None):
        query = "SELECT d.*, p.name AS person_name FROM debts d LEFT JOIN persons p ON d.person_id = p.id"
        params = []
        if search:
            query += " WHERE d.title LIKE ? OR d.category LIKE ? OR p.name LIKE ?"
            params = [f"%{search}%"] * 3
        query += " ORDER BY d.date DESC"
        c = self.conn.cursor()
        c.execute(query, params)
        return c.fetchall()

    def get_debt(self, debt_id):
        c = self.conn.cursor()
        c.execute("SELECT * FROM debts WHERE id = ?", (debt_id,))
        return c.fetchone()

    def get_installments(self, debt_id=None):
        c = self.conn.cursor()
        if debt_id:
            c.execute("SELECT i.*, d.title FROM installments i JOIN debts d ON i.debt_id = d.id WHERE debt_id = ? ORDER BY due_date", (debt_id,))
        else:
            c.execute("SELECT i.*, d.title FROM installments i JOIN debts d ON i.debt_id = d.id ORDER BY due_date")
        return c.fetchall()

    def get_overdue_installments(self):
        today = datetime.now().strftime('%Y-%m-%d')
        c = self.conn.cursor()
        c.execute("SELECT i.*, d.title FROM installments i JOIN debts d ON i.debt_id = d.id WHERE paid = 0 AND due_date < ? ORDER BY due_date", (today,))
        return c.fetchall()

    def get_person_balances(self):
        c = self.conn.cursor()
        c.execute("SELECT p.*, IFNULL(SUM(d.total), 0) AS total_debt, IFNULL(SUM(d.paid), 0) AS total_paid FROM persons p LEFT JOIN debts d ON d.person_id = p.id GROUP BY p.id")
        return c.fetchall()

    def get_monthly_report(self, year, month):
        start = f"{year:04d}-{month:02d}-01"
        c = self.conn.cursor()
        c.execute("SELECT i.*, d.title, d.currency FROM installments i JOIN debts d ON i.debt_id = d.id WHERE due_date BETWEEN ? AND ? ORDER BY due_date", (start, f"{year:04d}-{month:02d}-31"))
        return c.fetchall()

    def _create_installments_for_debt(self, debt_id):
        debt = self.get_debt(debt_id)
        if not debt:
            return
        paid = debt['paid']
        remaining = max(0, debt['total'] - paid)
        months = max(1, debt['months'])
        if remaining <= 0:
            return
        installment_amount = round(remaining / months, 2)
        try:
            start_date = datetime.strptime(debt['date'], '%Y-%m-%d')
        except Exception:
            start_date = datetime.now()
        c = self.conn.cursor()
        c.execute("DELETE FROM installments WHERE debt_id = ?", (debt_id,))
        for i in range(months):
            due_date = (start_date + timedelta(days=30 * i)).strftime('%Y-%m-%d')
            c.execute("INSERT INTO installments(debt_id, due_date, amount) VALUES (?, ?, ?)", (debt_id, due_date, installment_amount))
        self.conn.commit()

    def mark_installment_paid(self, installment_id):
        c = self.conn.cursor()
        paid_date = datetime.now().strftime('%Y-%m-%d')
        c.execute("UPDATE installments SET paid = 1, paid_date = ? WHERE id = ?", (paid_date, installment_id))
        self.conn.commit()
        c.execute("SELECT debt_id, amount FROM installments WHERE id = ?", (installment_id,))
        row = c.fetchone()
        if row:
            current_paid = self.get_debt(row['debt_id'])['paid']
            new_paid = current_paid + row['amount']
            self.update_debt_paid(row['debt_id'], new_paid)
            self._create_installments_for_debt(row['debt_id'])

    def get_totals(self):
        c = self.conn.cursor()
        c.execute("SELECT SUM(total) AS total, SUM(paid) AS paid, SUM(total - paid) AS remaining FROM debts")
        return c.fetchone()

    def get_weekly_installments(self):
        today = datetime.now().date()
        week = today + timedelta(days=7)
        c = self.conn.cursor()
        c.execute("SELECT i.*, d.title FROM installments i JOIN debts d ON i.debt_id = d.id WHERE i.paid = 0 AND i.due_date BETWEEN ? AND ? ORDER BY i.due_date", (today.strftime('%Y-%m-%d'), week.strftime('%Y-%m-%d')))
        return c.fetchall()

    def get_installment_summary(self):
        c = self.conn.cursor()
        c.execute("SELECT COUNT(*) AS total, SUM(paid) AS paid_count FROM installments WHERE paid = 1")
        return c.fetchone()

    def export_database(self, target_path):
        self.conn.commit()
        self.conn.close()
        import shutil
        shutil.copyfile(self.db_path, target_path)
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row

    def import_database(self, source_path):
        self.conn.close()
        import shutil
        shutil.copyfile(source_path, self.db_path)
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._create_tables()

    def close(self):
        self.conn.close()
