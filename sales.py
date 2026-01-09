import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import sqlite3, os
import textwrap
import platform
import subprocess
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
import sv_ttk

# -----------------------------------------------------------
# FUNCTION: Auto-generate invoices from ims.db supplier table
# -----------------------------------------------------------
def generate_invoices_from_db(db_path):
    """Generate .txt invoices automatically from the supplier table of ims.db"""
    bill_dir = os.path.join(os.getcwd(), "Shop Manager", "bill")
    os.makedirs(bill_dir, exist_ok=True)

    if not os.path.exists(db_path):
        print("⚠️ Database not found:", db_path)
        return

    con = sqlite3.connect(db_path)
    cur = con.cursor()

    try:
        cur.execute("SELECT invoice, name, item, total, contact, date FROM supplier")
        suppliers = cur.fetchall()

        for inv, name, item, total, contact, date in suppliers:
            file_path = os.path.join(bill_dir, f"{inv}.txt")

            if not os.path.exists(file_path):
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(f"Invoice No: {inv}\n")
                    f.write(f"Supplier Name: {name}\n")
                    f.write(f"Date: {date}\n")
                    f.write(f"Contact: {contact}\n")
                    f.write("--------------------------------\n")
                    f.write(f"Items Supplied: {item}\n")
                    f.write(f"Total Amount: {total}\n")
                    f.write("--------------------------------\n")
                    f.write("Thank you for your supply!\n")

        print("✅ Invoices generated from ims.db successfully.")

    except Exception as e:
        print("Database error:", e)
    con.close()


# -----------------------------------------------------------
# CLASS: Sales / Bill Viewer (Windows 11 style)
# -----------------------------------------------------------
class SalesClass:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1100x500+320+220")
        self.root.title("Shop Manager — Supplier Bills")
        self.root.resizable(False, False)
        self.root.focus_force()

        sv_ttk.set_theme("light")
        # ---------------- Frame Title Font Styles ----------------
        style = ttk.Style()

        # Available Invoices frame title
        style.configure(
            "InvoicesFrame.TLabelframe.Label",
            font=("Segoe UI Variable", 14, "bold")
        )
        # Invoice Preview frame title
        style.configure(
            "PreviewFrame.TLabelframe.Label",
            font=("Segoe UI Variable", 14, "bold")
        )


        # ---------------- Variables ----------------
        self.bill_list = []
        self.var_invoice = tk.StringVar()

        # ---------------- Title ---------------------
        lbl_title = ttk.Label(
            self.root,
            text="View Supplier Bills",
            font=("Segoe UI Variable", 28, "bold"),
            anchor="center"
        )
        lbl_title.pack(side=tk.TOP, fill=tk.X, pady=20)

        # ---------------- Search Section ----------------
        search_frame = tk.Frame(self.root, bg="white")
        search_frame.pack(fill=tk.X, pady=10)

        tk.Label(search_frame, text="Invoice No:",
                font=("Segoe UI Variable", 15), bg="white").pack(side=tk.LEFT)

        tk.Entry(search_frame, textvariable=self.var_invoice,
                font=("Segoe UI Variable", 10),
                bg="white", relief="solid").pack(side=tk.LEFT, padx=10)

        tk.Button(search_frame, text="Search",
                bg="#2196F3", fg="white",
                font=("Segoe UI", 11, "bold"),
                relief="flat", padx=3, pady=5, width=8, cursor="hand2",
                command=self.search).pack(side=tk.LEFT, padx=5)

        tk.Button(search_frame, text="Clear",
                bg="#9E9E9E", fg="white",
                font=("Segoe UI", 11, "bold"),
                relief="flat", padx=3, pady=5, width=8, cursor="hand2",
                command=self.clear).pack(side=tk.LEFT, padx=5)

        tk.Button(search_frame, text="Save PDF",
                bg="#4CAF50", fg="white",
                font=("Segoe UI", 11, "bold"),
                relief="flat", padx=3, pady=5, width=8, cursor="hand2",
                command=self._save_current_invoice_pdf).pack(side=tk.LEFT, padx=5)

        tk.Button(search_frame, text="Print",
                bg="#F44336", fg="white",
                font=("Segoe UI", 11, "bold"),
                relief="flat", padx=3, pady=5, width=8, cursor="hand2",
                command=self._print_current_invoice).pack(side=tk.LEFT, padx=5)

        # ---------------- Main Body ----------------
        main_frame = ttk.Frame(self.root, padding=(20, 10))
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Bill List Frame
        list_frame = ttk.LabelFrame(
            main_frame,
            text="Available Invoices",
            padding=10,
            style="InvoicesFrame.TLabelframe"
        )
        list_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

        self.sales_list = tk.Listbox(
            list_frame,
            font=("Segoe UI Variable", 11),
            bg="white",
            bd=0,
            highlightthickness=1,
            relief="solid",
            selectmode=tk.SINGLE
        )
        self.sales_list.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.sales_list.bind("<ButtonRelease-1>", self.get_data)

        scroll_y = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.sales_list.yview)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        self.sales_list.config(yscrollcommand=scroll_y.set)

        # Bill Area Frame
        bill_frame = ttk.LabelFrame(
            main_frame,
            text="Invoice Preview",
            padding=10,
            style="PreviewFrame.TLabelframe"
        )
        bill_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.bill_area = tk.Text(
            bill_frame,
            bg="#f8f9fa",
            font=("Consolas", 11),
            wrap="word",
            relief="flat",
            height=15
        )
        self.bill_area.pack(fill=tk.BOTH, expand=True)

        scroll_y2 = ttk.Scrollbar(bill_frame, orient=tk.VERTICAL, command=self.bill_area.yview)
        scroll_y2.pack(side=tk.RIGHT, fill=tk.Y)
        self.bill_area.config(yscrollcommand=scroll_y2.set)

        # ---------------- Optional Image / Branding ----------------
        img_path = "Shop Manager/images/cat2.jpg"
        if os.path.exists(img_path):
            try:
                self.bill_photo = Image.open(img_path).resize((220, 180))
                self.bill_photo = ImageTk.PhotoImage(self.bill_photo)
                img_label = ttk.Label(main_frame, image=self.bill_photo)
                img_label.pack(side=tk.RIGHT, padx=20)
            except Exception:
                pass

        # ---------------- Auto-generate Invoices ----------------
        generate_invoices_from_db("ims.db")

        # ---------------- Load Bills ----------------
        self.show()

    # ------------------------------------------------------------------
    def show(self):
        """Show all bills in the listbox."""
        self.bill_list.clear()
        self.sales_list.delete(0, tk.END)

        bill_path = os.path.join(os.getcwd(), "Shop Manager", "bill")
        os.makedirs(bill_path, exist_ok=True)

        for filename in os.listdir(bill_path):
            if filename.endswith(".txt"):
                clean_name = filename.replace(".txt", "").strip()
                self.sales_list.insert(tk.END, filename)
                self.bill_list.append(clean_name)

    # ------------------------------------------------------------------
    def get_data(self, event):
        """Load bill details when an item is clicked."""
        try:
            index_ = self.sales_list.curselection()
            if not index_:
                return
            file_name = self.sales_list.get(index_)
            with open(f"Shop Manager/bill/{file_name}", "r", encoding="utf-8") as fp:
                content = fp.read()
            self.bill_area.delete("1.0", tk.END)
            self.bill_area.insert(tk.END, content)
        except Exception as e:
            messagebox.showerror("Error", f"Error loading file: {e}", parent=self.root)

    # ------------------------------------------------------------------
    def search(self):
        """Search for a bill by invoice number."""
        invoice = self.var_invoice.get().strip()
        if invoice == "":
            messagebox.showerror("Error", "Invoice number is required", parent=self.root)
            return

        # case-insensitive match
        matches = [b for b in self.bill_list if b.lower() == invoice.lower()]
        if matches:
            inv = matches[0]
            try:
                with open(f"Shop Manager/bill/{inv}.txt", "r", encoding="utf-8") as fp:
                    content = fp.read()
                self.bill_area.delete("1.0", tk.END)
                self.bill_area.insert(tk.END, content)
                # select item in listbox
                for idx, name in enumerate(self.sales_list.get(0, tk.END)):
                    if os.path.splitext(name)[0].lower() == inv.lower():
                        self.sales_list.selection_clear(0, tk.END)
                        self.sales_list.selection_set(idx)
                        self.sales_list.see(idx)
                        break
            except Exception as e:
                messagebox.showerror("Error", f"Unable to open file: {e}", parent=self.root)
        else:
            messagebox.showerror("Error", "Invalid Invoice No.", parent=self.root)

    # ------------------------------------------------------------------
    def clear(self):
        """Clear bill area and reload all bills."""
        self.var_invoice.set("")
        self.bill_area.delete("1.0", tk.END)
        self.show()

    # ---------------- PDF & Print helpers ----------------
    def create_pdf_from_invoice(self, invoice):
        """
        Create a PDF from the invoice text file.
        Returns path to the PDF or None on failure.
        """
        try:
            bill_dir = os.path.join(os.getcwd(), "Shop Manager", "bill")
            txt_path = os.path.join(bill_dir, f"{invoice}.txt")
            pdf_path = os.path.join(bill_dir, f"{invoice}.pdf")

            if not os.path.exists(txt_path):
                messagebox.showerror("Error", f"Invoice file not found: {txt_path}", parent=self.root)
                return None

            # Read the invoice text
            with open(txt_path, "r", encoding="utf-8") as f:
                text = f.read()

            # Create PDF
            c = canvas.Canvas(pdf_path, pagesize=A4)
            width, height = A4
            left_margin = 40
            right_margin = 40
            y = height - 50  # start position

            # Header
            c.setFont("Helvetica-Bold", 16)
            c.drawString(left_margin, y, f"Invoice: {invoice}")
            y -= 22

            c.setFont("Helvetica", 10)
            c.drawString(left_margin, y, f"Generated: {platform.node()}")
            y -= 18
            c.line(left_margin, y, width - right_margin, y)
            y -= 18

            # Body text - wrap lines
            c.setFont("Helvetica", 10)
            wrapped = []
            for paragraph in text.splitlines():
                if paragraph.strip() == "":
                    wrapped.append("")  # blank line
                else:
                    lines = textwrap.wrap(paragraph, width=95)
                    if not lines:
                        wrapped.append("")
                    else:
                        wrapped.extend(lines)

            line_height = 12
            for line in wrapped:
                if y < 60:  # new page
                    c.showPage()
                    y = height - 50
                    c.setFont("Helvetica", 10)
                c.drawString(left_margin, y, line)
                y -= line_height

            c.save()
            return pdf_path
        except Exception as e:
            messagebox.showerror("PDF Error", f"Failed to create PDF: {e}", parent=self.root)
            return None

    def print_invoice(self, invoice):
        """
        Create PDF (if needed) and send to printer.
        On Windows uses os.startfile(pdf_path, "print").
        On other OS tries to call lpr.
        """
        try:
            bill_dir = os.path.join(os.getcwd(), "Shop Manager", "bill")
            pdf_path = os.path.join(bill_dir, f"{invoice}.pdf")
            txt_path = os.path.join(bill_dir, f"{invoice}.txt")

            if not os.path.exists(txt_path):
                messagebox.showerror("Error", "Invoice file not found to print.", parent=self.root)
                return

            # create/overwrite pdf
            created_pdf = self.create_pdf_from_invoice(invoice)
            if not created_pdf:
                return  # error already shown

            # Platform specific printing
            system = platform.system()
            if system == "Windows":
                try:
                    # This sends file to the default printer (Windows)
                    os.startfile(created_pdf, "print")
                    messagebox.showinfo("Print", "Sent to default printer.", parent=self.root)
                except Exception as e:
                    messagebox.showerror("Print Error", f"Printing failed: {e}", parent=self.root)
            else:
                try:
                    # unix-like: use lpr
                    os.system(f'lpr "{created_pdf}"')
                    messagebox.showinfo("Print", "Sent to printer (lpr).", parent=self.root)
                except Exception as e:
                    messagebox.showerror("Print Error", f"Printing failed: {e}", parent=self.root)
        except Exception as e:
            messagebox.showerror("Print Error", f"Unexpected error: {e}", parent=self.root)

    # ---------------- helpers to act on current selection ----------------
    def _get_selected_invoice(self):
        # prefer invoice in search box, otherwise selection from list
        invoice = self.var_invoice.get().strip()
        if invoice:
            return invoice
        sel = self.sales_list.curselection()
        if sel:
            name = self.sales_list.get(sel)
            return os.path.splitext(name)[0]
        return None
    
    def _open_file(self, path):
        try:
            if platform.system() == "Windows":
                os.startfile(path)
            elif platform.system() == "Darwin":  # macOS
                subprocess.run(["open", path], check=False)
            else:  # Linux
                subprocess.run(["xdg-open", path], check=False)
        except Exception as e:
            messagebox.showerror("Open File Error", f"Could not open file:\n{e}", parent=self.root)

    def _save_current_invoice_pdf(self):
        invoice = self._get_selected_invoice()
        if not invoice:
            messagebox.showerror("Error", "No invoice selected or entered.", parent=self.root)
            return

        pdf_path = self.create_pdf_from_invoice(invoice)
        if not pdf_path:
            return  # PDF generation failed

        # After saving, ask the user
        choice = messagebox.askquestion(
            "PDF Created",
            f"PDF saved at:\n{pdf_path}\n\nDo you want to open it?",
            icon="question"
        )

        if choice == "yes":
            self._open_file(pdf_path)
        # If 'no' → do nothing

    def _print_current_invoice(self):
        invoice = self._get_selected_invoice()
        if not invoice:
            messagebox.showerror("Error", "No invoice selected or entered.", parent=self.root)
            return
        self.print_invoice(invoice)


# -----------------------------------------------------------
# RUN APPLICATION
# -----------------------------------------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = SalesClass(root)
    root.mainloop()
