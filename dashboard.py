from tkinter import *
from tkinter import ttk
import sv_ttk
from PIL import Image, ImageTk
from tkinter import messagebox
import time
import sqlite3
import os
from employee import employeeClass
from supplier import supplierClass
from sales import SalesClass
from product import productClass
from customer import CustomerClass

class IMS:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1350x750+80+30")
        self.root.title("Shop Manager")
        self.root.resizable(False, False)
        self.root.config(bg="#F5F7FA")

        sv_ttk.set_theme("light") 

        # ---------------- Path Setup ----------------
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        self.IMAGES_DIR = os.path.join(BASE_DIR, "images")
        self.BILL_DIR = os.path.join(BASE_DIR, "Shop Manager", "bill")
        self.DB_PATH = os.path.join(BASE_DIR, "ims.db")



        # ---------------- Header ----------------
        header = Frame(self.root, bg="#2E72C0")
        header.place(x=0, y=0, relwidth=1, height=80)

        Label(
            header, text="Shop Manager",
            font=("Segoe UI", 28, "bold"), fg="white", bg="#2E72C0"
        ).pack(expand=True, pady=10)

        #---------------- Clock ----------------
        self.lbl_clock = Label(
            self.root,
            text="Welcome \t \t Date: DD-MM-YYYY \t Time: HH:MM:SS",
            bg="#1B4965", fg="white", font=("Segoe UI", 11)
        )
        self.lbl_clock.place(x=0, y=80, relwidth=1, height=30)

        #---------------- Left Menu ----------------
        menu = Frame(self.root, bg="white", highlightbackground="#D9D9D9", highlightthickness=1)
        menu.place(x=0, y=110, width=200, height=650)

        Label(menu, text="MENU", bg="#1879CE", fg="white", font=("Segoe UI", 14, "bold")).pack(fill=X)

        options = [("Employees", self.employee), ("Suppliers", self.supplier),
                   ("Product", self.product), ("Customer", self.customer), ("Sales", self.sales), ("Exit", self.root.destroy)]

        for name, cmd in options:
            ttk.Button(menu, text=name, command=cmd).pack(fill=X, padx=10, pady=8)

        #---------------- Dashboard ----------------
        dashboard = Frame(self.root, bg="#F5F7FA")
        dashboard.place(x=220, y=120, width=1100, height=620)

        self.cards = {
            "Employee": 0,
            "Supplier": 0,
            "Product": 0,
            "Customer": 0,
            "Sales": 0
        }

        colors = ["#0096FF", "#FF6F61", "#28C76F", "#6C63FF", "#FFA500"]
        labels = list(self.cards.keys())
        self.card_widgets = {}

        for i, key in enumerate(labels):
            frame = Frame(dashboard, bg="white", highlightbackground="#EBEBF0", highlightthickness=1)
            frame.place(x=(i%3)*360 + 10, y=(i//3)*250 + 10, width=350, height=230)

            lbl = Label(frame, text=f"{key}\n[ 0 ]", font=("Segoe UI", 22, "bold"),
                        fg=colors[i], bg="white")
            lbl.place(relx=0.5, rely=0.5, anchor="center")

            self.card_widgets[key] = lbl

        self.update_content()

    # ---------------- Menu Commands ----------------
    def employee(self):
        self.new_win = Toplevel(self.root)
        self.new_obj = employeeClass(self.new_win)

    def supplier(self):
        self.new_win = Toplevel(self.root)
        self.new_obj = supplierClass(self.new_win)

    def product(self):
        self.new_win = Toplevel(self.root)
        self.new_obj = productClass(self.new_win)

    def customer(self):
        self.new_win = Toplevel(self.root)
        self.new_obj = CustomerClass(self.new_win)
    
    def sales(self):
        self.new_win = Toplevel(self.root)
        self.new_obj = SalesClass(self.new_win)

    # ---------------- Content Updater ----------------
    def update_content(self):
        try:
            con = sqlite3.connect(self.DB_PATH)
            cur = con.cursor()

            def safe_count(table):
                try:
                    cur.execute(f"SELECT * FROM {table}")
                    return len(cur.fetchall())
                except:
                    return 0

            total_products = safe_count("product")
            total_employee = safe_count("employee")
            total_supplier = safe_count("supplier")
            total_customer = safe_count("customer")
            #total_sales = safe_count("sales")
            bill_count = len([f for f in os.listdir(self.BILL_DIR)
             if f.endswith(".txt")
            ]) if os.path.exists(self.BILL_DIR) else 0

            # update card text
            self.card_widgets["Product"].config(text=f"Product\n[ {total_products} ]")
            self.card_widgets["Employee"].config(text=f"Employee\n[ {total_employee} ]")
            self.card_widgets["Supplier"].config(text=f"Supplier\n[ {total_supplier} ]")
            self.card_widgets["Customer"].config(text=f"Customer\n[ {total_customer} ]")
            self.card_widgets["Sales"].config(text=f"Sales\n[ {bill_count} ]")

            time_ = time.strftime("%I:%M:%S %p")
            date_ = time.strftime("%d-%m-%Y")

            self.lbl_clock.config(text=f"Welcome\t Date: {date_}\t Time: {time_}")
            self.lbl_clock.after(1000, self.update_content)

        except Exception as ex:
            messagebox.showerror("Error", f"Error due to: {str(ex)}", parent=self.root)

if __name__ == "__main__":
    root = Tk()
    obj = IMS(root)
    root.mainloop()
