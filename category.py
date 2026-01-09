from tkinter import *
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import sqlite3
import sv_ttk

class categoryClass:
    def __init__(self, root):
        self.root = root
        self.root.geometry("900x480+350+250")
        self.root.title("Category Management")
        self.root.resizable(False, False)

        sv_ttk.set_theme("light")

        # Variables
        self.var_cat_id = StringVar()
        self.var_name = StringVar()

        # ========== Header ==========
        header = Frame(self.root, bg="#1f6aa5", height=60)
        header.pack(fill=X)

        title = Label(header, text="Manage Product Category", font=("Segoe UI", 18, "bold"),
                      bg="#1f6aa5", fg="white", pady=10)
        title.pack(fill=X)

        # ========== Left Frame (Inputs) ==========
        left_frame = Frame(self.root, padx=20, pady=20)
        left_frame.place(x=10, y=80, width=400, height=350)

        Label(left_frame, text="Category Name", font=("Segoe UI", 12)).grid(row=0, column=0, sticky=W)
        self.txt_name = ttk.Entry(left_frame, textvariable=self.var_name, width=30)
        self.txt_name.grid(row=1, column=0, pady=5)

        # ===== Buttons Frame =====
        btn_frame = Frame(left_frame)
        btn_frame.grid(row=2, column=0, pady=15)

        # Add Button - Green
        btn_add = Button(btn_frame, text="Add", bg="#4CAF50", fg="white",
                 font=("Segoe UI", 11, "bold"), relief="flat",
                 padx=10, pady=5, width=10, cursor="hand2",
                 command=self.add)
        btn_add.grid(row=0, column=0, pady=10, padx=5)

        # Delete Button - Red
        btn_delete = Button(btn_frame, text="Delete", bg="#f44336", fg="white",
                    font=("Segoe UI", 11, "bold"), relief="flat",
                    padx=10, pady=5, width=10, cursor="hand2",
                    command=self.delete)
        btn_delete.grid(row=0, column=1, pady=10, padx=5)

        # Clear Button - Grey
        btn_clear = Button(left_frame, text="Clear", bg="#607D8B", fg="white",
                   font=("Segoe UI", 11, "bold"), relief="flat",
                   padx=10, pady=5, width=22, cursor="hand2",
                   command=self.clear)
        btn_clear.grid(row=3, column=0, pady=10, padx=5)

        # ========== Category Table ==========
        table_frame = Frame(self.root, bd=1, relief=SOLID)
        table_frame.place(x=430, y=80, width=450, height=350)

        scroll_y = Scrollbar(table_frame, orient=VERTICAL)
        scroll_x = Scrollbar(table_frame, orient=HORIZONTAL)

        self.CategoryTable = ttk.Treeview(table_frame,
                                          columns=("cid", "name"),
                                          yscrollcommand=scroll_y.set,
                                          xscrollcommand=scroll_x.set)

        scroll_y.pack(side=RIGHT, fill=Y)
        scroll_x.pack(side=BOTTOM, fill=X)
        scroll_y.config(command=self.CategoryTable.yview)
        scroll_x.config(command=self.CategoryTable.xview)
        
        self.CategoryTable.heading("cid", text="ID")
        self.CategoryTable.heading("name", text="Category Name")
        self.CategoryTable["show"] = "headings"
        self.CategoryTable.column("cid", width=80)
        self.CategoryTable.column("name", width=250)
        self.CategoryTable.pack(fill=BOTH, expand=True)

        self.CategoryTable.bind("<ButtonRelease-1>", self.get_data)
        self.show()

    # ================= Functions =================

    def add(self):
        con = sqlite3.connect("ims.db")
        cur = con.cursor()
        try:
            if self.var_name.get() == "":
                messagebox.showerror("Error", "Category Name is required", parent=self.root)
                return

            cur.execute("SELECT * FROM category WHERE name=?", (self.var_name.get(),))
            if cur.fetchone():
                messagebox.showerror("Error", "Category already exists", parent=self.root)
            else:
                cur.execute("INSERT INTO category(name) VALUES(?)", (self.var_name.get(),))
                con.commit()
                messagebox.showinfo("Success", "Category Added", parent=self.root)
                self.clear()
        except Exception as ex:
            messagebox.showerror("Error", f"Error: {str(ex)}")
        finally:
            con.close()
            self.show()

    def show(self):
        con = sqlite3.connect("ims.db")
        cur = con.cursor()
        cur.execute("SELECT * FROM category")
        rows = cur.fetchall()
        self.CategoryTable.delete(*self.CategoryTable.get_children())
        for row in rows:
            self.CategoryTable.insert("", END, values=row)
        con.close()

    def get_data(self, ev):
        f = self.CategoryTable.focus()
        data = self.CategoryTable.item(f)['values']
        self.var_cat_id.set(data[0])
        self.var_name.set(data[1])

    def delete(self):
        if self.var_cat_id.get() == "":
            messagebox.showerror("Error", "Select a category", parent=self.root)
            return

        con = sqlite3.connect("ims.db")
        cur = con.cursor()
        cur.execute("DELETE FROM category WHERE cid=?", (self.var_cat_id.get(),))
        con.commit()
        con.close()
        messagebox.showinfo("Success", "Category Deleted", parent=self.root)
        self.clear()

    def clear(self):
        self.var_cat_id.set("")
        self.var_name.set("")
        self.show()

# Run
if __name__ == "__main__":
    root = Tk()
    app = categoryClass(root)
    root.mainloop()
