import shutil
from tkinter import filedialog, messagebox


def export_database(db_path, target_path=None):
    if not target_path:
        target_path = filedialog.asksaveasfilename(defaultextension='.db', filetypes=[('SQLite Database', '*.db')], title='تصدير قاعدة البيانات')
    if not target_path:
        return
    shutil.copyfile(db_path, target_path)
    messagebox.showinfo('نسخ احتياطي', f'تم تصدير قاعدة البيانات إلى:\n{target_path}')


def import_database(db_path, source_path=None):
    if not source_path:
        source_path = filedialog.askopenfilename(filetypes=[('SQLite Database', '*.db')], title='استيراد قاعدة البيانات')
    if not source_path:
        return
    result = messagebox.askyesno('استيراد', 'هل تريد استيراد قاعدة البيانات الحالية واستبدالها؟')
    if result:
        shutil.copyfile(source_path, db_path)
        messagebox.showinfo('استيراد', 'تم استيراد قاعدة البيانات بنجاح. أعد تشغيل التطبيق.')
