import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm


def format_currency(amount, currency='IQD'):
    try:
        return f"{amount:,.0f} {currency}"
    except Exception:
        return f"{amount} {currency}"


def export_to_excel(df, filename):
    df.to_excel(filename, index=False)


def export_to_pdf(df, filename):
    c = canvas.Canvas(filename, pagesize=A4)
    width, height = A4
    c.setFont('Helvetica', 10)
    y = height - 2 * cm
    for idx, col in enumerate(df.columns):
        c.drawString(2 * cm + idx * 4 * cm, y, str(col))
    y -= 1 * cm
    for _, row in df.iterrows():
        for idx, col in enumerate(df.columns):
            c.drawString(2 * cm + idx * 4 * cm, y, str(row[col]))
        y -= 0.7 * cm
        if y < 3 * cm:
            c.showPage()
            y = height - 2 * cm
    c.save()
