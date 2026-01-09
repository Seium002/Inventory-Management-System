from tkinter import *
from tkinter import ttk, messagebox
import sqlite3
import sv_ttk 

class employeeClass:
    def __init__(self, root):
        self.root = root
        self.root.title("Shop Manager")
        self.root.geometry("1150x650+80+30")
        self.root.config(bg="#F5F6FA")

        # Apply Sun Valley Theme
        sv_ttk.set_theme("light")

        # ===== Variables =====
        self.var_emp_id = StringVar()
        self.var_name = StringVar()
        self.var_email = StringVar()
        self.var_gender = StringVar(value="Male")
        self.var_contact = StringVar()
        self.var_salary = StringVar()

        # ===== Title =====
        title = Label(self.root, text="Employee Management",
                      font=("Segoe UI", 22, "bold"),
                      bg="#4A7AFD", fg="white", pady=10)
        title.pack(side=TOP, fill=X)

        # ===== Input Frame =====
        frame = Frame(self.root, bd=1, relief=SOLID, bg="white", padx=15, pady=15)
        frame.place(x=20, y=70, width=450, height=560)

        Label(frame, text="Employee Details", font=("Segoe UI", 14, "bold"), bg="white").grid(row=0, columnspan=2, pady=10)

        form_fields = [
            ("Name", self.var_name),
            ("Email", self.var_email),
            ("Contact", self.var_contact),
            ("Salary", self.var_salary),
        ]

        r = 1
        for text, var in form_fields:
            Label(frame, text=text, font=("Segoe UI", 11), bg="white").grid(row=r, column=0, sticky="w", pady=6)
            ttk.Entry(frame, textvariable=var, width=25).grid(row=r, column=1, pady=6)
            r += 1

        # Gender
        Label(frame, text="Gender", font=("Segoe UI", 11), bg="white").grid(row=r, column=0, sticky="w", pady=6)
        gender_cb = ttk.Combobox(frame, textvariable=self.var_gender,
        values=("Male", "Female", "Other"), state="readonly")
        gender_cb.grid(row=r, column=1, pady=6)
        r += 1

        # Address
        Label(frame, text="Address", font=("Segoe UI", 11), bg="white").grid(row=r, column=0, sticky="w", pady=6)
        self.txt_address = Text(frame, height=4, width=25, font=("Segoe UI", 10))
        self.txt_address.grid(row=r, column=1, pady=6)

        # Button
        btn_save = Button(frame, text="Save", bg="#4CAF50", fg="white",
        font=("Segoe UI", 11, "bold"), relief="flat",
        padx=10, pady=5, width=5, cursor="hand2", command=self.add)
        btn_save.grid(row=7, column=0, pady=10)

        btn_update = Button(frame, text="Update", bg="#2196F3", fg="white",
        font=("Segoe UI", 11, "bold"), relief="flat",
        padx=10, pady=5, width=5, cursor="hand2", command=self.update)
        btn_update.grid(row=7, column=1, pady=10)

        btn_delete = Button(frame, text="Delete", bg="#E53935", fg="white",
        font=("Segoe UI", 11, "bold"), relief="flat",
        padx=10, pady=5, width=5, cursor="hand2", command=self.delete)
        btn_delete.grid(row=8, column=0, pady=5)

        btn_clear = Button(frame, text="Clear", bg="#757575", fg="white",
        font=("Segoe UI", 11, "bold"), relief="flat",
        padx=10, pady=5, width=5, cursor="hand2", command=self.clear)
        btn_clear.grid(row=8, column=1)
        
        # ===== Table Frame =====
        table_frame = Frame(self.root, bd=1, relief=SOLID, bg="white")
        table_frame.place(x=490, y=70, width=640, height=560)

        Label(table_frame, text="Employee Records", font=("Segoe UI", 14, "bold"),
              bg="white").pack(side=TOP, fill=X, pady=8)

        scrollx = Scrollbar(table_frame, orient=HORIZONTAL)
        scrolly = Scrollbar(table_frame, orient=VERTICAL)

        self.EmployeeTable = ttk.Treeview(
            table_frame,
            columns=("eid", "name", "email", "gender", "contact", "address", "salary"),
            xscrollcommand=scrollx.set,
            yscrollcommand=scrolly.set
        )

        scrollx.pack(side=BOTTOM, fill=X)
        scrolly.pack(side=RIGHT, fill=Y)
        scrollx.config(command=self.EmployeeTable.xview)
        scrolly.config(command=self.EmployeeTable.yview)

        headings = ["ID", "Name", "Email", "Gender", "Contact", "Address", "Salary"]
        for i, col in enumerate(("eid","name","email","gender","contact","address","salary")):
            self.EmployeeTable.heading(col, text=headings[i], anchor="center")
            self.EmployeeTable.column(col, width=120, anchor="center")

        self.EmployeeTable["show"] = "headings"
        self.EmployeeTable.pack(fill=BOTH, expand=1)
        self.EmployeeTable.bind("<ButtonRelease-1>", self.get_data)

        self.show()

    # ================= CRUD FUNCTIONS =================
    def add(self):
        con = sqlite3.connect("ims.db")
        cur = con.cursor()

        if self.var_name.get() == "":
            messagebox.showerror("Error", "Name Required", parent=self.root)
            return
        
        cur.execute("SELECT * FROM employee WHERE email=?", (self.var_email.get(),))
        if cur.fetchone():
            messagebox.showerror("Error", "Email already exists", parent=self.root)
        else:
            cur.execute("""
                INSERT INTO employee(name, email, gender, contact, address, salary)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                self.var_name.get(),
                self.var_email.get(),
                self.var_gender.get(),
                self.var_contact.get(),
                self.txt_address.get("1.0", END),
                self.var_salary.get()
            ))
            con.commit()
            self.show()
            self.clear()
        con.close()

    def show(self):
        con = sqlite3.connect("ims.db")
        cur = con.cursor()
        cur.execute("SELECT eid, name, email, gender, contact, address, salary FROM employee")
        rows = cur.fetchall()
        self.EmployeeTable.delete(*self.EmployeeTable.get_children())
        for row in rows:
            self.EmployeeTable.insert("", END, values=row)
        con.close()

    def get_data(self, ev):
        row = self.EmployeeTable.focus()
        data = self.EmployeeTable.item(row)["values"]
        self.var_emp_id.set(data[0])
        self.var_name.set(data[1])
        self.var_email.set(data[2])
        self.var_gender.set(data[3])
        self.var_contact.set(data[4])
        self.txt_address.delete("1.0", END)
        self.txt_address.insert(END, data[5])
        self.var_salary.set(data[6])

    def update(self):
        if self.var_emp_id.get() == "":
            messagebox.showerror("Error", "Select record first", parent=self.root)
            return
        
        con = sqlite3.connect("ims.db")
        cur = con.cursor()
        cur.execute("""
            UPDATE employee SET 
            name=?, email=?, gender=?, contact=?, address=?, salary=?
            WHERE eid=?
        """, (
            self.var_name.get(),
            self.var_email.get(),
            self.var_gender.get(),
            self.var_contact.get(),
            self.txt_address.get("1.0", END),
            self.var_salary.get(),
            self.var_emp_id.get()
        ))
        con.commit()
        con.close()
        self.show()
        self.clear()

    def delete(self):
        if self.var_emp_id.get() == "":
            messagebox.showerror("Error", "Select record first", parent=self.root)
            return
        
        con = sqlite3.connect("ims.db")
        cur = con.cursor()
        cur.execute("DELETE FROM employee WHERE eid=?", (self.var_emp_id.get(),))
        con.commit()
        con.close()
        self.show()
        self.clear()

    def clear(self):
        self.var_emp_id.set("")
        self.var_name.set("")
        self.var_email.set("")
        self.var_gender.set("Male")
        self.var_contact.set("")
        self.var_salary.set("")
        self.txt_address.delete("1.0", END)

if __name__ == "__main__":
    root = Tk()
    obj = employeeClass(root)
    root.mainloop()
