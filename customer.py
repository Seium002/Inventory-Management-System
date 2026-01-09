from tkinter import *
import tkinter as tk
from tkinter import Button, ttk, messagebox
import sv_ttk
import sqlite3
import os
from datetime import datetime


# ---------------- Invoice Generator ----------------
def generate_customer_invoice(invoice, name, product, price, amount, contact, date):
    bill_dir = os.path.join(os.getcwd(), "Shop Manager", "bill")
    os.makedirs(bill_dir, exist_ok=True)

    file_path = os.path.join(bill_dir, f"{invoice}.txt")
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(f"Invoice No: {invoice}\n")
        f.write(f"Customer Name: {name}\n")
        f.write(f"Date: {date}\n")
        f.write(f"Contact: {contact}\n")
        f.write("--------------------------------\n")
        f.write(f"Product: {product}\n")
        f.write(f"Price: {price}\n")
        f.write(f"Amount: {amount}\n")
        f.write("--------------------------------\n")
        try:
            total = float(price) * float(amount)
            f.write(f"Total: {total}\n")
        except:
            f.write("Total: Invalid price/amount\n")
        f.write("Thank you for shopping with us!\n")


# ---------------- Customer Class ----------------
class CustomerClass:
    def __init__(self, root):
        self.root = root
        self.root.title("Customer Management | Shop Manager")
        self.root.geometry("900x500+350+220")
        self.root.resizable(False, False)

        # Apply modern sv_ttk theme
        sv_ttk.set_theme("light")

        # ---------------- Variables ----------------
        self.var_invoice = tk.StringVar()
        self.var_name = tk.StringVar()
        self.var_product = tk.StringVar()
        self.var_price = tk.StringVar()
        self.var_amount = tk.StringVar()
        self.var_contact = tk.StringVar()
        self.var_date = tk.StringVar()

        # ---------------- Title ----------------
        title = ttk.Label(
            self.root,
            text="Customer Management",
            font=("Segoe UI", 22, "bold"),
            anchor="center"
        )
        title.pack(side=tk.TOP, fill=tk.X, pady=15)

        # ---------------- Frame ----------------
        form_frame = ttk.Frame(self.root, padding=15)
        form_frame.pack(fill=tk.X)

        # --- Row 1 ---
        ttk.Label(form_frame, text="Invoice No:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        ttk.Entry(form_frame, textvariable=self.var_invoice, width=25).grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(form_frame, text="Customer Name:").grid(row=0, column=2, sticky="w", padx=5, pady=5)
        ttk.Entry(form_frame, textvariable=self.var_name, width=25).grid(row=0, column=3, padx=5, pady=5)

        # --- Row 2 ---
        ttk.Label(form_frame, text="Product:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        ttk.Entry(form_frame, textvariable=self.var_product, width=25).grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(form_frame, text="Price:").grid(row=1, column=2, sticky="w", padx=5, pady=5)
        ttk.Entry(form_frame, textvariable=self.var_price, width=25).grid(row=1, column=3, padx=5, pady=5)

        # --- Row 3 ---
        ttk.Label(form_frame, text="Amount:").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        ttk.Entry(form_frame, textvariable=self.var_amount, width=25).grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(form_frame, text="Contact:").grid(row=2, column=2, sticky="w", padx=5, pady=5)
        ttk.Entry(form_frame, textvariable=self.var_contact, width=25).grid(row=2, column=3, padx=5, pady=5)

        # --- Row 4 ---
        ttk.Label(form_frame, text="Date:").grid(row=3, column=0, sticky="w", padx=5, pady=5)
        ttk.Entry(form_frame, textvariable=self.var_date, width=25).grid(row=3, column=1, padx=5, pady=5)

        # ---------------- Buttons ----------------
        btn_frame = ttk.Frame(form_frame)
        btn_frame.grid(row=5, column=0, columnspan=4, pady=15)


        Button(btn_frame, text="Save", bg="#2196F3", fg="white",
               font=("Segoe UI", 11, "bold"), relief="flat",
               padx=3, pady=5, width=10, cursor="hand2",
               command=self.save).grid(row=0, column=0, padx=5)

        Button(btn_frame, text="Update", bg="#4CAF50", fg="white",
               font=("Segoe UI", 11, "bold"), relief="flat",
               padx=3, pady=5, width=10, cursor="hand2",
               command=self.update).grid(row=0, column=1, padx=5)

        Button(btn_frame, text="Delete", bg="#f44336", fg="white",
               font=("Segoe UI", 11, "bold"), relief="flat",
               padx=3, pady=5, width=10, cursor="hand2",
               command=self.delete).grid(row=0, column=2, padx=5)

        Button(btn_frame, text="Clear", bg="#607D8B", fg="white",
               font=("Segoe UI", 11, "bold"), relief="flat",
               padx=3, pady=5, width=10, cursor="hand2",
               command=self.clear).grid(row=0, column=3, padx=5)
        # ---------------- Customer Table ----------------
        table_frame = ttk.Frame(self.root, padding=10)
        table_frame.pack(fill=tk.BOTH, expand=True)

        scroll_y = ttk.Scrollbar(table_frame, orient=tk.VERTICAL)
        self.CustomerTable = ttk.Treeview(
            table_frame,
            columns=("invoice", "name", "product", "price", "amount", "contact", "date"),
            yscrollcommand=scroll_y.set,
            show="headings"
        )
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_y.config(command=self.CustomerTable.yview)

        for col in ("invoice", "name", "product", "price", "amount", "contact", "date"):
            self.CustomerTable.heading(col, text=col.capitalize())
            self.CustomerTable.column(col, width=120, anchor="center")

        self.CustomerTable.pack(fill=tk.BOTH, expand=True)
        self.CustomerTable.bind("<ButtonRelease-1>", self.get_data)

        self.show()

    # ---------------- Database Operations ----------------
    def save(self):
        if self.var_invoice.get() == "" or self.var_name.get() == "":
            messagebox.showerror("Error", "Invoice and Name are required", parent=self.root)
            return

        con = sqlite3.connect("ims.db")
        cur = con.cursor()
        try:
            cur.execute("INSERT INTO customer (invoice, name, product, price, amount, contact, date) VALUES (?, ?, ?, ?, ?, ?, ?)", (
                self.var_invoice.get(),
                self.var_name.get(),
                self.var_product.get(),
                self.var_price.get(),
                self.var_amount.get(),
                self.var_contact.get(),
                self.var_date.get()
            ))
            con.commit()
            generate_customer_invoice(
                self.var_invoice.get(),
                self.var_name.get(),
                self.var_product.get(),
                self.var_price.get(),
                self.var_amount.get(),
                self.var_contact.get(),
                self.var_date.get()
            )
            messagebox.showinfo("Success", "Customer Added & Invoice Generated", parent=self.root)
            self.show()
            self.clear()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Invoice already exists!", parent=self.root)
        except Exception as e:
            messagebox.showerror("Error", f"Error saving data: {e}", parent=self.root)
        finally:
            con.close()

    def show(self):
        con = sqlite3.connect("ims.db")
        cur = con.cursor()
        cur.execute("SELECT * FROM customer")
        rows = cur.fetchall()
        self.CustomerTable.delete(*self.CustomerTable.get_children())
        for row in rows:
            self.CustomerTable.insert("", tk.END, values=row)
        con.close()

    def get_data(self, event):
        selected = self.CustomerTable.focus()
        data = self.CustomerTable.item(selected)
        row = data["values"]
        if row:
            self.var_invoice.set(row[0])
            self.var_name.set(row[1])
            self.var_product.set(row[2])
            self.var_price.set(row[3])
            self.var_amount.set(row[4])
            self.var_contact.set(row[5])
            self.var_date.set(row[6])

    def update(self):
        if self.var_invoice.get() == "":
            messagebox.showerror("Error", "Select a record to update", parent=self.root)
            return

        con = sqlite3.connect("ims.db")
        cur = con.cursor()
        cur.execute("""
            UPDATE customer SET name=?, product=?, price=?, amount=?, contact=?, date=? WHERE invoice=?
        """, (
            self.var_name.get(),
            self.var_product.get(),
            self.var_price.get(),
            self.var_amount.get(),
            self.var_contact.get(),
            self.var_date.get(),
            self.var_invoice.get()
        ))
        con.commit()
        con.close()
        generate_customer_invoice(
            self.var_invoice.get(),
            self.var_name.get(),
            self.var_product.get(),
            self.var_price.get(),
            self.var_amount.get(),
            self.var_contact.get(),
            self.var_date.get()
        )
        messagebox.showinfo("Success", "Customer Updated & Invoice Regenerated", parent=self.root)
        self.show()

    def delete(self):
        if self.var_invoice.get() == "":
            messagebox.showerror("Error", "Select a record to delete", parent=self.root)
            return

        con = sqlite3.connect("ims.db")
        cur = con.cursor()
        cur.execute("DELETE FROM customer WHERE invoice=?", (self.var_invoice.get(),))
        con.commit()
        con.close()

        # Delete invoice file if exists
        file_path = os.path.join("Shop Manager", "bill", f"{self.var_invoice.get()}.txt")
        if os.path.exists(file_path):
            os.remove(file_path)

        messagebox.showinfo("Success", "Customer Deleted", parent=self.root)
        self.show()
        self.clear()

    def clear(self):
        self.var_invoice.set("")
        self.var_name.set("")
        self.var_product.set("")
        self.var_price.set("")
        self.var_amount.set("")
        self.var_contact.set("")
        self.var_date.set(datetime.now().strftime("%Y-%m-%d"))
        self.CustomerTable.selection_remove(self.CustomerTable.selection())


# ---------------- Main Run ----------------
if __name__ == "__main__":
    root = tk.Tk()
    obj = CustomerClass(root)
    root.mainloop()
