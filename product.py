from tkinter import *
from PIL import Image, ImageTk
from tkinter import ttk, messagebox
import sqlite3
import sv_ttk  # ✅ Windows 11 modern theme

class productClass:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1100x500+320+220")
        self.root.title("Shop Manager")
        self.root.resizable(False, False)
        self.root.config(bg="white")
        self.root.focus_force()

        sv_ttk.set_theme("light")  # or "dark" for dark mode

        #---------------------------------------
        #----------- Variables -------------
        self.sup_list = []
        self.name_list = []
        self.fetch_sup()

        self.var_pid = StringVar()
        self.var_sup = StringVar()
        self.var_name = StringVar()
        self.var_price = StringVar()
        self.var_qty = StringVar()
        self.var_status = StringVar(value="Available")
        self.var_searchby = StringVar(value="Select")
        self.var_searchtxt = StringVar()

        # ===== Product Frame =====
        product_Frame = ttk.Frame(self.root, padding=15)
        product_Frame.place(x=10, y=10, width=500, height=480)

        title = Label(product_Frame, text="Manage Product Details",
                      font=("Segoe UI Semibold", 18), bg="#2563eb", fg="white")
        title.pack(side=TOP, fill=X, pady=(0, 10))

        # ===== Labels & Inputs =====
        label_font = ("Segoe UI", 12)

        ttk.Label(product_Frame, text="Supplier:", font=label_font).place(x=20, y=80)
        ttk.Label(product_Frame, text="Name:", font=label_font).place(x=20, y=130)
        ttk.Label(product_Frame, text="Price:", font=label_font).place(x=20, y=180)
        ttk.Label(product_Frame, text="Quantity:", font=label_font).place(x=20, y=230)

        cmb_name = ttk.Combobox(product_Frame, textvariable=self.var_sup, values=self.sup_list, state='readonly')
        cmb_name.place(x=140, y=75, width=250)
        cmb_name.current(0)

        cmb_name = ttk.Combobox(product_Frame, textvariable=self.var_name, values=self.name_list, state='readonly')
        cmb_name.place(x=140, y=130, width=250)
        cmb_name.current(0)

        ttk.Entry(product_Frame, textvariable=self.var_price).place(x=140, y=180, width=250)
        ttk.Entry(product_Frame, textvariable=self.var_qty).place(x=140, y=230, width=250)

        cmb_status = ttk.Combobox(product_Frame, textvariable=self.var_status,
                                  values=("Available", "Not Available"), state='readonly')
        cmb_status.place(x=140, y=280, width=250)
        cmb_status.current(0)

        # ===== Buttons =====
        btn_frame = ttk.Frame(product_Frame)
        btn_frame.place(x=0, y=370, width=480)

        Button(btn_frame, text="Save", bg="#2196F3", fg="white",
               font=("Segoe UI", 11, "bold"), relief="flat",
               padx=3, pady=5, width=10, cursor="hand2",
               command=self.add).grid(row=0, column=0, padx=5)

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
        # ===== Search Frame =====
        SearchFrame = ttk.LabelFrame(self.root, text="Search Product", padding=10)
        SearchFrame.place(x=500, y=10, width=600, height=80)

        ttk.Combobox(SearchFrame, textvariable=self.var_searchby,
                     values=("Select", "Supplier", "Name"), state='readonly').place(x=10, y=10, width=150)
        ttk.Entry(SearchFrame, textvariable=self.var_searchtxt).place(x=180, y=10, width=250)
        ttk.Button(SearchFrame, text="Search", command=self.search).place(x=450, y=8, width=120, height=30)

        # ===== Product Table =====
        table_frame = ttk.Frame(self.root)
        table_frame.place(x=480, y=100, width=600, height=390)

        scrollx = ttk.Scrollbar(table_frame, orient=HORIZONTAL)
        scrolly = ttk.Scrollbar(table_frame, orient=VERTICAL)

        self.ProductTable = ttk.Treeview(table_frame,
                                         columns=("pid", "Supplier", "name", "price", "qty", "status"),
                                         yscrollcommand=scrolly.set, xscrollcommand=scrollx.set)
        scrollx.pack(side=BOTTOM, fill=X)
        scrolly.pack(side=RIGHT, fill=Y)
        scrollx.config(command=self.ProductTable.xview)
        scrolly.config(command=self.ProductTable.yview)

        self.ProductTable.heading("pid", text="P ID")
        self.ProductTable.heading("Supplier", text="Supplier")
        self.ProductTable.heading("name", text="Name")
        self.ProductTable.heading("price", text="Price")
        self.ProductTable.heading("qty", text="Quantity")
        self.ProductTable.heading("status", text="Status")
        self.ProductTable["show"] = "headings"

        for col in ("pid", "Supplier", "name", "price", "qty", "status"):
            self.ProductTable.column(col, width=100, anchor=CENTER)

        self.ProductTable.pack(fill=BOTH, expand=1)
        self.ProductTable.bind("<ButtonRelease-1>", self.get_data)

        self.show()

    #---------------------------------------------------------------
    def fetch_sup(self):
        """Fetch suppliers and items from supplier table"""
        try:
            self.sup_list = ["Select"]
            self.name_list = ["Select"]
            con = sqlite3.connect("ims.db")
            cur = con.cursor()
            cur.execute("SELECT DISTINCT name FROM supplier WHERE name != ''")
            names = [r[0] for r in cur.fetchall()]
            cur.execute("SELECT DISTINCT item FROM supplier WHERE item != ''")
            items = [r[0] for r in cur.fetchall()]
            self.sup_list.extend(names)
            self.name_list.extend(items)
            con.close()
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to: {str(ex)}", parent=self.root)

    #---------------------------------------------------------------
    def add(self):
        con = sqlite3.connect("ims.db")
        cur = con.cursor()
        try:
            if self.var_sup.get() == "Select" or self.var_name.get() == "Select":
                messagebox.showerror("Error", "All fields are required", parent=self.root)
                return
            cur.execute("SELECT * FROM product WHERE name=?", (self.var_name.get(),))
            if cur.fetchone():
                messagebox.showerror("Error", "Product already exists", parent=self.root)
            else:
                cur.execute("INSERT INTO product(Supplier, name, price, qty, status) VALUES(?,?,?,?,?)",
                            (self.var_sup.get(), self.var_name.get(),
                             self.var_price.get(), self.var_qty.get(), self.var_status.get()))
                con.commit()
                messagebox.showinfo("Success", "Product Added Successfully", parent=self.root)
                self.show()
                self.clear()
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to: {str(ex)}", parent=self.root)
        finally:
            con.close()

    #---------------------------------------------------------------
    def show(self):
        con = sqlite3.connect("ims.db")
        cur = con.cursor()
        try:
            cur.execute("SELECT pid, Supplier, name, price, qty, status FROM product")
            rows = cur.fetchall()
            self.ProductTable.delete(*self.ProductTable.get_children())
            for row in rows:
                self.ProductTable.insert("", END, values=row)
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to : {str(ex)}", parent=self.root)
        finally:
            con.close()

    #---------------------------------------------------------------
    def get_data(self, ev):
        f = self.ProductTable.focus()
        content = self.ProductTable.item(f)
        row = content["values"]
        if row:
            self.var_pid.set(row[0])
            self.var_sup.set(row[1])
            self.var_name.set(row[2])
            self.var_price.set(row[3])
            self.var_qty.set(row[4])
            self.var_status.set(row[5])

    #---------------------------------------------------------------
    def update(self):
        con = sqlite3.connect("ims.db")
        cur = con.cursor()
        try:
            if self.var_pid.get() == "":
                messagebox.showerror("Error", "Please select product from list", parent=self.root)
                return
            cur.execute("UPDATE product SET Supplier=?, name=?, price=?, qty=?, status=? WHERE pid=?",
                        (self.var_sup.get(), self.var_name.get(), self.var_price.get(),
                         self.var_qty.get(), self.var_status.get(), self.var_pid.get()))
            con.commit()
            messagebox.showinfo("Success", "Product Updated Successfully", parent=self.root)
            self.show()
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to : {str(ex)}", parent=self.root)
        finally:
            con.close()

    #---------------------------------------------------------------
    def delete(self):
        con = sqlite3.connect("ims.db")
        cur = con.cursor()
        try:
            if self.var_pid.get() == "":
                messagebox.showerror("Error", "Select Product from the list", parent=self.root)
                return
            if messagebox.askyesno("Confirm", "Do you really want to delete?", parent=self.root):
                cur.execute("DELETE FROM product WHERE pid=?", (self.var_pid.get(),))
                con.commit()
                messagebox.showinfo("Delete", "Product Deleted Successfully", parent=self.root)
                self.clear()
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to : {str(ex)}", parent=self.root)
        finally:
            con.close()

    #---------------------------------------------------------------
    def clear(self):
        self.var_sup.set("Select")
        self.var_name.set("Select")
        self.var_price.set("")
        self.var_qty.set("")
        self.var_status.set("Available")
        self.var_pid.set("")
        self.var_searchby.set("Select")
        self.var_searchtxt.set("")
        self.show()

    #---------------------------------------------------------------
    def search(self):
        con = sqlite3.connect("ims.db")
        cur = con.cursor()
        try:
            if self.var_searchby.get() == "Select":
                messagebox.showerror("Error", "Select Search By option", parent=self.root)
                return
            query = f"SELECT pid, Supplier, name, price, qty, status FROM product WHERE {self.var_searchby.get()} LIKE ?"
            cur.execute(query, ('%' + self.var_searchtxt.get() + '%',))
            rows = cur.fetchall()
            self.ProductTable.delete(*self.ProductTable.get_children())
            for row in rows:
                self.ProductTable.insert("", END, values=row)
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to : {str(ex)}", parent=self.root)
        finally:
            con.close()


if __name__ == "__main__":
    root = Tk()
    obj = productClass(root)
    root.mainloop()
