import sqlite3
import os
from datetime import datetime
from tkinter import *
from tkinter import ttk, messagebox
from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "invoices.db")
TEMPLATE_IMAGE = os.path.join(BASE_DIR, "invoice_template.jpg")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS invoices (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        receipt_no TEXT, date TEXT,
        user_id TEXT, name TEXT, address TEXT,
        subscription_plan TEXT, price_per_month REAL, total REAL,
        renewed_date TEXT, expire_date TEXT, payment_mode TEXT,
        received_by TEXT
    )""")
    conn.commit()
    conn.close()

def save_invoice_to_db(data):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""INSERT INTO invoices
        (receipt_no, date, user_id, name, address, subscription_plan, price_per_month, total, renewed_date, expire_date, payment_mode, received_by)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""", data)
    conn.commit()
    conn.close()

def generate_pdf(data, pdf_path):
    # data: dictionary with keys matching form fields
    c = canvas.Canvas(pdf_path, pagesize=A4)
    width, height = A4

    # Draw background template image filling the page
    try:
        img = Image.open(TEMPLATE_IMAGE)
        img_w, img_h = img.size
        aspect = img_w / img_h
        # Fit image to A4 width
        new_w = width
        new_h = width / aspect
        if new_h < height:
            # center vertically
            y = (height - new_h) / 2
        else:
            new_h = height
            new_w = height * aspect
            y = 0
        c.drawImage(ImageReader(TEMPLATE_IMAGE), 0, 0, width=width, height=height)
    except Exception as e:
        print("Could not load template image:", e)

    # Choose positions based on the provided design.
    def draw_text(x, y, text, size=10):
        c.setFont("Helvetica", size)
        c.drawString(x, y, text)

    # Top-right: Date and Receipt no
    draw_text(420, 770, f"Receipt no. : {data['receipt_no']}", size=10)
    draw_text(420, 754, f"Date : {data['date']}", size=10)

    # Left: User Id, Name, Address
    draw_text(60, 700, f"User Id : {data['user_id']}", size=11)
    draw_text(60, 680, f"Name : {data['name']}", size=11)
    addr_lines = split_text(data['address'], 40)
    ay = 660
    for line in addr_lines:
        draw_text(60, ay, line, size=10)
        ay -= 12

    # Table header area: subscription plan row
    draw_text(60, 560, "SUBSCRIPTION PLAN", size=10)
    draw_text(310, 560, "PRICE / MONTH", size=10)
    draw_text(500, 560, "TOTAL", size=10)

    # Plan row
    draw_text(60, 540, data['subscription_plan'], size=10)
    draw_text(310, 540, f"{data['price_per_month']}", size=10)
    draw_text(500, 540, f"{data['total']}", size=10)

    # Renewed and Expire date
    draw_text(60, 420, f"Renewed Date : {data['renewed_date']}", size=10)
    draw_text(60, 402, f"Expire Date : {data['expire_date']}", size=10)

    # Total amount box on right
    draw_text(420, 320, "Total Amount :", size=11)
    draw_text(540, 320, f"{data['total']}", size=11)

    # Payment mode
    draw_text(60, 290, f"Payment Mode : {data['payment_mode']}", size=10)

    # Received By
    draw_text(60, 240, f"Received By : {data['received_by']}", size=10)

    c.showPage()
    c.save()

def split_text(text, n):
    words = text.split()
    lines = []
    cur = ""
    for w in words:
        if len(cur) + len(w) + 1 <= n:
            cur = (cur + " " + w).strip()
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

class InvoiceApp:
    def __init__(self, root):
        self.root = root
        root.title("Invoice Generator - Jay Ganesh Broadband Services")
        root.geometry("720x560")

        frm = Frame(root, padx=10, pady=10)
        frm.pack(fill=BOTH, expand=True)

        Label(frm, text="User Id").grid(row=0, column=0, sticky=W)
        self.user_id = Entry(frm); self.user_id.grid(row=0, column=1, sticky=W)

        Label(frm, text="Name").grid(row=1, column=0, sticky=W)
        self.name = Entry(frm, width=40); self.name.grid(row=1, column=1, columnspan=3, sticky=W)

        Label(frm, text="Address").grid(row=2, column=0, sticky=NW)
        self.address = Text(frm, width=40, height=4); self.address.grid(row=2, column=1, columnspan=3, sticky=W)

        Label(frm, text="Subscription Plan").grid(row=3, column=0, sticky=W)
        self.plan = Entry(frm); self.plan.grid(row=3, column=1, sticky=W)

        Label(frm, text="Price / Month").grid(row=3, column=2, sticky=W)
        self.price = Entry(frm); self.price.grid(row=3, column=3, sticky=W)

        Label(frm, text="Renewed Date (YYYY-MM-DD)").grid(row=4, column=0, sticky=W)
        self.renewed = Entry(frm); self.renewed.grid(row=4, column=1, sticky=W)

        Label(frm, text="Expire Date (YYYY-MM-DD)").grid(row=4, column=2, sticky=W)
        self.expire = Entry(frm); self.expire.grid(row=4, column=3, sticky=W)

        Label(frm, text="Payment Mode").grid(row=5, column=0, sticky=W)
        self.payment_var = StringVar(value="Online")
        ttk.Combobox(frm, textvariable=self.payment_var, values=["Online","Cash","Card","UPI"]).grid(row=5, column=1, sticky=W)

        Label(frm, text="Received By").grid(row=5, column=2, sticky=W)
        self.received_by = Entry(frm); self.received_by.grid(row=5, column=3, sticky=W)

        btn_frame = Frame(frm, pady=10)
        btn_frame.grid(row=6, column=0, columnspan=4)

        Button(btn_frame, text="Generate & Save Invoice", command=self.generate_invoice).grid(row=0, column=0, padx=5)
        Button(btn_frame, text="Quit", command=root.quit).grid(row=0, column=1, padx=5)

    def generate_invoice(self):
        receipt_no = get_next_receipt_no()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            price_val = float(self.price.get() or 0)
        except:
            price_val = 0.0
        data = {
            'receipt_no': receipt_no,
            'date': now,
            'user_id': self.user_id.get(),
            'name': self.name.get(),
            'address': self.address.get("1.0", END).strip(),
            'subscription_plan': self.plan.get(),
            'price_per_month': price_val,
            'total': price_val,
            'renewed_date': self.renewed.get(),
            'expire_date': self.expire.get(),
            'payment_mode': self.payment_var.get(),
            'received_by': self.received_by.get()
        }

        save_invoice_to_db((data['receipt_no'], data['date'], data['user_id'], data['name'], data['address'],
                           data['subscription_plan'], data['price_per_month'], data['total'], data['renewed_date'],
                           data['expire_date'], data['payment_mode'], data['received_by']))

        out_dir = os.path.join(BASE_DIR, "generated_invoices")
        os.makedirs(out_dir, exist_ok=True)
        pdf_path = os.path.join(out_dir, f"invoice_{data['receipt_no']}.pdf")
        generate_pdf(data, pdf_path)

        messagebox.showinfo("Saved", f"Invoice saved and PDF generated:\n{pdf_path}")

def get_next_receipt_no():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT MAX(id) FROM invoices")
    r = c.fetchone()[0]
    conn.close()
    next_no = (r or 0) + 1
    return str(next_no).zfill(4)

def main():
    init_db()
    root = Tk()
    app = InvoiceApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
