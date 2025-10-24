import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import os
from fpdf import FPDF
from datetime import datetime

# =======================
# 📁 Directory Setup
# =======================
DATA_DIR = os.path.join(os.getcwd(), "data")
INVOICE_DIR = os.path.join(DATA_DIR, "invoices")

# ✅ FIX for FileExistsError
if os.path.exists(INVOICE_DIR) and not os.path.isdir(INVOICE_DIR):
    os.remove(INVOICE_DIR)
os.makedirs(INVOICE_DIR, exist_ok=True)

# =======================
# 🗄️ Database Setup
# =======================
DB_PATH = os.path.join(DATA_DIR, "restaurant.db")
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR, exist_ok=True)

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    table_no TEXT,
    items TEXT,
    total REAL,
    gst REAL,
    grand_total REAL,
    date TEXT
)
""")
conn.commit()

# =======================
# 🧾 PDF Generation
# =======================
def generate_invoice_pdf(order_id, table_no, items, total, gst, grand_total):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, "Restaurant POS Invoice", ln=True, align="C")

    pdf.set_font("Arial", size=12)
    pdf.cell(0, 10, f"Order ID: {order_id}", ln=True)
    pdf.cell(0, 10, f"Table No: {table_no}", ln=True)
    pdf.cell(0, 10, f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=True)
    pdf.ln(5)

    pdf.set_font("Arial", "B", 12)
    pdf.cell(100, 10, "Item", 1)
    pdf.cell(40, 10, "Qty", 1)
    pdf.cell(40, 10, "Price", 1)
    pdf.ln()

    pdf.set_font("Arial", size=12)
    for item in items:
        pdf.cell(100, 10, item[0], 1)
        pdf.cell(40, 10, str(item[1]), 1)
        pdf.cell(40, 10, f"{item[2]:.2f}", 1)
        pdf.ln()

    pdf.cell(0, 10, f"Subtotal: ₹{total:.2f}", ln=True, align="R")
    pdf.cell(0, 10, f"GST (5%): ₹{gst:.2f}", ln=True, align="R")
    pdf.cell(0, 10, f"Grand Total: ₹{grand_total:.2f}", ln=True, align="R")

    filename = os.path.join(INVOICE_DIR, f"invoice_{order_id}.pdf")
    pdf.output(filename)
    return filename

# =======================
# 🍽️ Main App Class
# =======================
class POSApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Restaurant POS System")
        self.root.geometry("900x600")
        self.root.config(bg="#f0f0f0")

        self.items = []
        self.create_widgets()

    def create_widgets(self):
        title = tk.Label(self.root, text="🍽️ Restaurant POS System", font=("Arial", 20, "bold"), bg="#222", fg="white", pady=10)
        title.pack(fill=tk.X)

        frame = tk.Frame(self.root, padx=10, pady=10, bg="#f0f0f0")
        frame.pack(fill=tk.BOTH, expand=True)

        # Table input
        tk.Label(frame, text="Table No:", font=("Arial", 12)).grid(row=0, column=0, sticky="w")
        self.table_entry = tk.Entry(frame, font=("Arial", 12))
        self.table_entry.grid(row=0, column=1, padx=5, pady=5)

        # Menu items
        tk.Label(frame, text="Item Name:", font=("Arial", 12)).grid(row=1, column=0, sticky="w")
        self.item_entry = tk.Entry(frame, font=("Arial", 12))
        self.item_entry.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(frame, text="Qty:", font=("Arial", 12)).grid(row=1, column=2, sticky="w")
        self.qty_entry = tk.Entry(frame, font=("Arial", 12), width=5)
        self.qty_entry.grid(row=1, column=3, padx=5, pady=5)

        tk.Label(frame, text="Price:", font=("Arial", 12)).grid(row=1, column=4, sticky="w")
        self.price_entry = tk.Entry(frame, font=("Arial", 12), width=10)
        self.price_entry.grid(row=1, column=5, padx=5, pady=5)

        add_btn = tk.Button(frame, text="Add Item", bg="#28a745", fg="white", font=("Arial", 12, "bold"), command=self.add_item)
        add_btn.grid(row=1, column=6, padx=10)

        # Treeview (Table)
        columns = ("item", "qty", "price")
        self.tree = ttk.Treeview(frame, columns=columns, show="headings")
        for col in columns:
            self.tree.heading(col, text=col.title())
        self.tree.grid(row=2, column=0, columnspan=7, pady=10, sticky="nsew")

        frame.grid_columnconfigure(6, weight=1)
        frame.grid_rowconfigure(2, weight=1)

        # Billing section
        bill_btn = tk.Button(self.root, text="Generate Bill", bg="#007bff", fg="white", font=("Arial", 14, "bold"), command=self.generate_bill)
        bill_btn.pack(side=tk.LEFT, padx=20, pady=10)

        report_btn = tk.Button(self.root, text="Sales Report", bg="#6c757d", fg="white", font=("Arial", 14, "bold"), command=self.show_report)
        report_btn.pack(side=tk.RIGHT, padx=20, pady=10)

    def add_item(self):
        item = self.item_entry.get().strip()
        qty = self.qty_entry.get().strip()
        price = self.price_entry.get().strip()

        if not item or not qty or not price:
            messagebox.showwarning("Input Error", "Please fill all fields.")
            return

        try:
            qty = int(qty)
            price = float(price)
        except ValueError:
            messagebox.showerror("Invalid Input", "Quantity and Price must be numbers.")
            return

        self.items.append((item, qty, price))
        self.tree.insert("", "end", values=(item, qty, price))
        self.item_entry.delete(0, tk.END)
        self.qty_entry.delete(0, tk.END)
        self.price_entry.delete(0, tk.END)

    def generate_bill(self):
        table_no = self.table_entry.get().strip()
        if not table_no:
            messagebox.showwarning("Missing Table No", "Please enter a table number.")
            return

        if not self.items:
            messagebox.showwarning("No Items", "Add at least one item.")
            return

        total = sum(qty * price for _, qty, price in self.items)
        gst = total * 0.05
        grand_total = total + gst

        cursor.execute("INSERT INTO orders (table_no, items, total, gst, grand_total, date) VALUES (?, ?, ?, ?, ?, ?)",
                       (table_no, str(self.items), total, gst, grand_total, datetime.now().strftime("%Y-%m-%d")))
        conn.commit()
        order_id = cursor.lastrowid

        pdf_path = generate_invoice_pdf(order_id, table_no, self.items, total, gst, grand_total)
        messagebox.showinfo("Success", f"Invoice generated!\nSaved at:\n{pdf_path}")

        self.tree.delete(*self.tree.get_children())
        self.items.clear()

    def show_report(self):
        report_win = tk.Toplevel(self.root)
        report_win.title("Sales Report")
        report_win.geometry("600x400")

        tree = ttk.Treeview(report_win, columns=("id", "table_no", "total", "gst", "grand_total", "date"), show="headings")
        for col in tree["columns"]:
            tree.heading(col, text=col.title())
        tree.pack(fill=tk.BOTH, expand=True)

        cursor.execute("SELECT id, table_no, total, gst, grand_total, date FROM orders ORDER BY id DESC")
        for row in cursor.fetchall():
            tree.insert("", "end", values=row)


# =======================
# 🚀 Run App
# =======================
if __name__ == "__main__":
    root = tk.Tk()
    app = POSApp(root)
    root.mainloop()
