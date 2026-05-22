import customtkinter as ctk
from tkinter import StringVar, scrolledtext
from urllib import request, parse
import json
from utils.rtl import _

class AIAssistantPage(ctk.CTkFrame):
    def __init__(self, parent, db, app=None):
        super().__init__(parent)
        self.db = db
        self.app = app
        self._build_ui()

    def _build_ui(self):
        ctk.CTkLabel(self, text=_('المساعد الذكي AI'), font=ctk.CTkFont(size=24, weight='bold'), anchor='e').pack(pady=(20,8), padx=20, fill='x')
        self.prompt_var = StringVar()
        ctk.CTkEntry(self, textvariable=self.prompt_var, placeholder_text=_('اكتب سؤالك أو طلب النصيحة بالعربي العامي'), justify='right').pack(fill='x', padx=20, pady=10)
        ctk.CTkButton(self, text=_('اسأل AI'), command=self.ask_ai).pack(padx=20, pady=8)
        self.output = scrolledtext.ScrolledText(self, wrap='word', font=('Tahoma', 12), padx=10, pady=10)
        self.output.pack(fill='both', expand=True, padx=20, pady=10)

    def ask_ai(self):
        prompt = self.prompt_var.get().strip()
        if not prompt:
            return
        key = self.db.get_setting('gemini_api_key', '')
        if not key:
            self.output.insert('end', _('مفتاح AI غير موجود. أضفه في الإعدادات أولاً.\n'))
            return
        self.output.insert('end', _('جاري التواصل مع AI...\n'))
        self.output.see('end')
        try:
            response = self._call_gemini(prompt, key)
            self.output.insert('end', _(f'AI: {response}\n'))
        except Exception as ex:
            self.output.insert('end', _(f'حدث خطأ: {ex}\n'))
        self.output.see('end')

    def _call_gemini(self, prompt, api_key):
        url = 'https://gemini.googleapis.com/v1/models/gemini-1.5-pro:predict'
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {api_key}'
        }
        data = {
            'instances': [
                {'input': f'أنت مساعد ذكي بالعربي العامي. {prompt}'}
            ]
        }
        req = request.Request(url, data=bytes(json.dumps(data), 'utf-8'), headers=headers, method='POST')
        with request.urlopen(req, timeout=30) as res:
            result = json.loads(res.read().decode('utf-8'))
            if 'predictions' in result and result['predictions']:
                return result['predictions'][0].get('content', 'ما تعرفتش أرد')
            return result.get('error', 'لم يتم الحصول على إجابة')
