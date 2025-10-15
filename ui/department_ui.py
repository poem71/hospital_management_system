# ui/department_ui.py
import customtkinter as ctk
from tkinter import ttk, messagebox
from services.department_service import DepartmentService
from config.database import SessionLocal
from ui.theme import COLORS, FONT, FONT_BOLD, HEADER_FONT

class DepartmentWindow(ctk.CTkToplevel):
    def __init__(self, user, parent_window=None):
        super().__init__()
        self.user = user
        self.parent_window = parent_window
        self.title("مدیریت بخش‌ها")
        self.geometry("850x600")
        self.minsize(750, 550)
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

        header_frame = ctk.CTkFrame(self, height=60, fg_color="#4A90E2")
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)
        ctk.CTkLabel(header_frame, text="🏢 مدیریت بخش‌ها", font=HEADER_FONT, text_color="white").pack(pady=15)

        form_card = ctk.CTkFrame(self, corner_radius=15, fg_color=COLORS["card_bg"])
        form_card.pack(fill="x", padx=20, pady=10)
        ctk.CTkLabel(form_card, text="فرم ثبت بخش جدید", font=FONT_BOLD, text_color="#4A90E2").pack(pady=(10, 5))

        # ---- فرم راست به چپ ----
        fields_frame = ctk.CTkFrame(form_card, fg_color="transparent")
        fields_frame.pack(padx=20, pady=10, fill="x")

        fields = [
            (":ظرفیت تخت", "bed_capacity", 100),
            (":نام بخش", "name", 180),
            (":رئیس بخش", "head", 180),
            (":تعداد کارکنان", "staff_count", 100),
            ]



        self.entries = {}
        for i, (label, key, width) in enumerate(fields):
            row, col = divmod(i, 2)

            # Entry قبل از Label
            entry_col = col * 2
            label_col = col * 2 + 1

            entry = ctk.CTkEntry(fields_frame, width=width, font=FONT, justify="right")
            entry.grid(row=row, column=entry_col, padx=5, pady=8, sticky="e")

            label_widget = ctk.CTkLabel(fields_frame, text=label + "", font=FONT, anchor="w")
            label_widget.grid(row=row, column=label_col, padx=5, pady=8, sticky="w")

            self.entries[key] = entry

        # تنظیم ستون‌ها برای تراز متقارن
        for i in range(4):
            fields_frame.grid_columnconfigure(i, weight=1)

        # ---- دکمه‌ها ----
        btn_frame = ctk.CTkFrame(form_card, fg_color="transparent")
        btn_frame.pack(pady=10)

        buttons = [
            ("پاک کردن", self.clear_form, "#6c757d"),
            ("حذف", self.delete_department, COLORS["danger"]),
            ("ویرایش", self.update_department, "#4A90E2"),
            ("افزودن", self.add_department, COLORS["success"])
        ]

        for text, cmd, color in buttons:
            hover_color = COLORS.get(f"{text.split()[0].lower()}_hover", "#555555") if text != "پاک کردن" else "#5a6268"
            ctk.CTkButton(
                btn_frame, text=text, command=cmd,
                width=100, height=35, font=FONT_BOLD,
                fg_color=color, hover_color=hover_color
            ).pack(side="left", padx=8)

        # ---- جدول راست به چپ ----
        table_card = ctk.CTkFrame(self, corner_radius=15, fg_color=COLORS["card_bg"])
        table_card.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        ctk.CTkLabel(table_card, text="لیست بخش‌ها", font=FONT_BOLD, text_color="#4A90E2").pack(pady=(10, 5))

        tree_frame = ctk.CTkFrame(table_card, fg_color="transparent")
        tree_frame.pack(fill="both", expand=True, padx=15, pady=10)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview",
                        background="#2a2d2e" if ctk.get_appearance_mode() == "Dark" else "white",
                        foreground="white" if ctk.get_appearance_mode() == "Dark" else "black",
                        rowheight=25,
                        fieldbackground="#2a2d2e" if ctk.get_appearance_mode() == "Dark" else "white",
                        font=FONT)
        style.configure("Treeview.Heading", background="#4A90E2", foreground="white", font=FONT_BOLD)
        style.map("Treeview", background=[('selected', COLORS["primary"])])

        # ستون‌ها از راست به چپ
        columns = ("head", "staff_count", "bed_capacity", "name", "id")
        headings = {
            "id": "شناسه",
            "name": "نام بخش",
            "bed_capacity": "ظرفیت تخت",
            "staff_count": "تعداد کارکنان",
            "head": "رئیس بخش"
        }

        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=12)
        for col in columns:
            self.tree.heading(col, text=headings[col], anchor="center")
            self.tree.column(col, width=130, anchor="center")

        self.tree.pack(side="right", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="left", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        self.load_departments()

    # ---------------- توابع CRUD ----------------
    def on_closing(self):
        if self.parent_window:
            self.parent_window.deiconify()
        self.destroy()

    def load_departments(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        db = SessionLocal()
        service = DepartmentService(db)
        try:
            deps = service.get_all_departments()
            for d in deps:
                self.tree.insert("", "end", values=(d.head, d.staff_count, d.bed_capacity, d.name, d.id))
        finally:
            db.close()

    def get_form_data(self):
        return {
            "name": self.entries["name"].get().strip(),
            "bed_capacity": int(self.entries["bed_capacity"].get()),
            "staff_count": int(self.entries["staff_count"].get()),
            "head": self.entries["head"].get().strip()
        }

    def add_department(self):
        try:
            data = self.get_form_data()
            if not data["name"] or not data["head"]:
                raise ValueError("نام بخش و رئیس بخش اجباری است!")
            db = SessionLocal()
            service = DepartmentService(db)
            service.create_department(data)
            db.close()
            self.load_departments()
            self.clear_form()
            messagebox.showinfo("موفقیت", "بخش با موفقیت اضافه شد!")
        except Exception as e:
            messagebox.showerror("خطا", str(e))

    def update_department(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("هشدار", "لطفاً یک بخش را انتخاب کنید!")
            return
        try:
            dept_id = self.tree.item(selected[0])["values"][-1]
            data = self.get_form_data()
            db = SessionLocal()
            service = DepartmentService(db)
            service.update_department(dept_id, data)
            db.close()
            self.load_departments()
            messagebox.showinfo("موفقیت", "اطلاعات بخش به‌روز شد!")
        except Exception as e:
            messagebox.showerror("خطا", str(e))

    def delete_department(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("هشدار", "لطفاً یک بخش را انتخاب کنید!")
            return
        if messagebox.askyesno("تأیید", "آیا مطمئن هستید؟"):
            dept_id = self.tree.item(selected[0])["values"][-1]
            try:
                db = SessionLocal()
                service = DepartmentService(db)
                service.delete_department(dept_id)
                db.close()
                self.load_departments()
                messagebox.showinfo("موفقیت", "بخش حذف شد!")
            except Exception as e:
                messagebox.showerror("خطا", str(e))

    def on_select(self, event):
        selected = self.tree.selection()
        if selected:
            values = self.tree.item(selected[0])["values"]
            self.entries["name"].delete(0, "end")
            self.entries["name"].insert(0, values[3])
            self.entries["bed_capacity"].delete(0, "end")
            self.entries["bed_capacity"].insert(0, str(values[2]))
            self.entries["staff_count"].delete(0, "end")
            self.entries["staff_count"].insert(0, str(values[1]))
            self.entries["head"].delete(0, "end")
            self.entries["head"].insert(0, values[0])

    def clear_form(self):
        for entry in self.entries.values():
            entry.delete(0, "end")
