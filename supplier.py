from tkinter import *
from tkinter import ttk, messagebox
import sqlite3
import sv_ttk

class supplierClass:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1100x500+220+190")
        self.root.title("Shop Manager")
        sv_ttk.set_theme("light")
        self.root.resizable(True, True)

        # ===== Variables =====
        self.var_sup_invoice = StringVar()
        self.var_name = StringVar()
        self.var_item = StringVar()
        self.var_total = StringVar()
        self.var_contact = StringVar()
        self.var_date = StringVar()

        # ===== Title =====
        title = Label(self.root, text="Supplier Management",
                      font=("Segoe UI", 22, "bold"), bg="#4A7AFD", fg="white")
        title.pack(side=TOP, fill=X)

        # ===== Input Frame =====
        frame = Frame(self.root, bd=2, relief=RIDGE, padx=10, pady=10)
        frame.place(x=10, y=60, width=550, height=420)

        Label(frame, text="Invoice No.", font=("Segoe UI", 14)).grid(row=0, column=0, sticky=W, pady=5)
        Entry(frame, textvariable=self.var_sup_invoice, width=33, font=("Segoe UI", 12)).grid(row=0, column=1, pady=5)

        Label(frame, text="Name", font=("Segoe UI", 14)).grid(row=1, column=0, sticky=W, pady=5)
        Entry(frame, textvariable=self.var_name, width=33, font=("Segoe UI", 12)).grid(row=1, column=1, pady=5)

        Label(frame, text="Item", font=("Segoe UI", 14)).grid(row=2, column=0, sticky=W, pady=5)
        Entry(frame, textvariable=self.var_item, width=33, font=("Segoe UI", 12)).grid(row=2, column=1, pady=5)

        Label(frame, text="Total", font=("Segoe UI", 14)).grid(row=3, column=0, sticky=W, pady=5)
        Entry(frame, textvariable=self.var_total, width=33, font=("Segoe UI", 12)).grid(row=3, column=1, pady=5)

        Label(frame, text="Contact", font=("Segoe UI", 14)).grid(row=4, column=0, sticky=W, pady=5)
        Entry(frame, textvariable=self.var_contact, width=33, font=("Segoe UI", 12)).grid(row=4, column=1, pady=5)

        Label(frame, text="Date", font=("Segoe UI", 14)).grid(row=5, column=0, sticky=W, pady=5)
        Entry(frame, textvariable=self.var_date, width=33, font=("Segoe UI", 12)).grid(row=5, column=1, pady=5)

        # ===== Buttons =====
        btn_frame = Frame(frame)
        btn_frame.grid(row=6, column=0, columnspan=2, pady=15)

        Button(btn_frame, text="Save", bg="#2196F3", fg="white",
               font=("Segoe UI", 11, "bold"), relief="flat",
               padx=10, pady=5, width=10, cursor="hand2",
               command=self.add).grid(row=0, column=0, padx=5)

        Button(btn_frame, text="Update", bg="#4CAF50", fg="white",
               font=("Segoe UI", 11, "bold"), relief="flat",
               padx=10, pady=5, width=10, cursor="hand2",
               command=self.update).grid(row=0, column=1, padx=5)

        Button(btn_frame, text="Delete", bg="#f44336", fg="white",
               font=("Segoe UI", 11, "bold"), relief="flat",
               padx=10, pady=5, width=10, cursor="hand2",
               command=self.delete).grid(row=0, column=2, padx=5)

        Button(btn_frame, text="Clear", bg="#607D8B", fg="white",
               font=("Segoe UI", 11, "bold"), relief="flat",
               padx=10, pady=5, width=10, cursor="hand2",
               command=self.clear).grid(row=0, column=3, padx=5)

        # ===== Table Frame =====
        table_frame = Frame(self.root, bd=3, relief=RIDGE)
        table_frame.place(x=560, y=60, width=470, height=420)

        scrollx = Scrollbar(table_frame, orient=HORIZONTAL)
        scrolly = Scrollbar(table_frame, orient=VERTICAL)

        self.SupplierTable = ttk.Treeview(
            table_frame,
            columns=("invoice", "name", "item", "total", "contact", "date"),
            xscrollcommand=scrollx.set,
            yscrollcommand=scrolly.set
        )

        scrollx.pack(side=BOTTOM, fill=X)
        scrolly.pack(side=RIGHT, fill=Y)
        scrollx.config(command=self.SupplierTable.xview)
        scrolly.config(command=self.SupplierTable.yview)

        for col, width in zip(("invoice", "name", "item", "total", "contact", "date"),
                              (100, 150, 150, 100, 150, 120)):
            self.SupplierTable.heading(col, text=col.upper())
            self.SupplierTable.column(col, width=width)

        self.SupplierTable["show"] = "headings"
        self.SupplierTable.pack(fill=BOTH, expand=1)
        self.SupplierTable.bind("<ButtonRelease-1>", self.get_data)

        self.create_table()
        self.show()

    # ===== CREATE TABLE (if not exists) =====
    def create_table(self):
        con = sqlite3.connect("ims.db")
        cur = con.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS supplier(
                invoice TEXT PRIMARY KEY,
                name TEXT,
                item TEXT,
                total TEXT,
                contact TEXT,
                date TEXT
            )
        """)
        con.commit()
        con.close()

    # ===== CRUD METHODS =====
    def add(self):
        con = sqlite3.connect("ims.db")
        cur = con.cursor()
        if self.var_sup_invoice.get() == "":
            messagebox.showerror("Error", "Invoice number is required", parent=self.root)
            con.close()
            return

        cur.execute("SELECT * FROM supplier WHERE invoice=?", (self.var_sup_invoice.get(),))
        if cur.fetchone():
            messagebox.showerror("Error", "Invoice already exists", parent=self.root)
        else:
            cur.execute("INSERT INTO supplier(invoice, name, item, total, contact, date) VALUES(?,?,?,?,?,?)",
                        (self.var_sup_invoice.get(),
                         self.var_name.get(),
                         self.var_item.get(),
                         self.var_total.get(),
                         self.var_contact.get(),
                         self.var_date.get()))
            con.commit()
            self.show()
            self.clear()
            messagebox.showinfo("Success", "Supplier added successfully", parent=self.root)
        con.close()

    def show(self):
        con = sqlite3.connect("ims.db")
        cur = con.cursor()
        cur.execute("SELECT * FROM supplier")
        rows = cur.fetchall()
        self.SupplierTable.delete(*self.SupplierTable.get_children())
        for row in rows:
            self.SupplierTable.insert("", END, values=row)
        con.close()

    def get_data(self, ev):
        row = self.SupplierTable.focus()
        data = self.SupplierTable.item(row)["values"]
        if data:
            self.var_sup_invoice.set(data[0])
            self.var_name.set(data[1])
            self.var_item.set(data[2])
            self.var_total.set(data[3])
            self.var_contact.set(data[4])
            self.var_date.set(data[5])

    def update(self):
        con = sqlite3.connect("ims.db")
        cur = con.cursor()
        if self.var_sup_invoice.get() == "":
            messagebox.showerror("Error", "Invoice number is required", parent=self.root)
            con.close()
            return

        cur.execute("SELECT * FROM supplier WHERE invoice=?", (self.var_sup_invoice.get(),))
        if not cur.fetchone():
            messagebox.showerror("Error", "Invalid invoice number", parent=self.root)
        else:
            cur.execute("UPDATE supplier SET name=?, item=?, total=?, contact=?, date=? WHERE invoice=?",
                        (self.var_name.get(),
                         self.var_item.get(),
                         self.var_total.get(),
                         self.var_contact.get(),
                         self.var_date.get(),
                         self.var_sup_invoice.get()))
            con.commit()
            self.show()
            self.clear()
            messagebox.showinfo("Success", "Supplier updated successfully", parent=self.root)
        con.close()

    def delete(self):
        con = sqlite3.connect("ims.db")
        cur = con.cursor()
        if self.var_sup_invoice.get() == "":
            messagebox.showerror("Error", "Invoice number is required", parent=self.root)
            con.close()
            return

        cur.execute("SELECT * FROM supplier WHERE invoice=?", (self.var_sup_invoice.get(),))
        if not cur.fetchone():
            messagebox.showerror("Error", "Invalid invoice number", parent=self.root)
        else:
            cur.execute("DELETE FROM supplier WHERE invoice=?", (self.var_sup_invoice.get(),))
            con.commit()
            self.show()
            self.clear()
            messagebox.showinfo("Deleted", "Supplier deleted successfully", parent=self.root)
        con.close()

    def clear(self):
        self.var_sup_invoice.set("")
        self.var_name.set("")
        self.var_item.set("")
        self.var_total.set("")
        self.var_contact.set("")
        self.var_date.set("")
        self.show()


if __name__ == "__main__":
    root = Tk()
    obj = supplierClass(root)
    root.mainloop()
