# ui/doctor_ui.py
import customtkinter as ctk
from tkinter import ttk, messagebox
from services.doctor_service import DoctorService
from config.database import SessionLocal
from ui.theme import COLORS, FONT, FONT_BOLD, HEADER_FONT

class DoctorWindow(ctk.CTkToplevel):
    def __init__(self, user, parent_window=None):
        super().__init__()
        self.user = user
        self.parent_window = parent_window
        self.title("مدیریت پزشکان")
        self.geometry("950x650")
        self.minsize(850, 600)
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

        # ---- سربرگ ----
        header_frame = ctk.CTkFrame(self, height=60, fg_color=COLORS["secondary"])
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)
        ctk.CTkLabel(header_frame, text="👨‍⚕️ مدیریت پزشکان", font=HEADER_FONT, text_color="white").pack(pady=15)

        # ---- بخش جستجو ----
        search_frame = ctk.CTkFrame(self)
        search_frame.pack(fill="x", padx=20, pady=(15, 10))

        self.search_var = ctk.StringVar()
        ctk.CTkEntry(search_frame, textvariable=self.search_var, width=250, font=FONT, justify="right").pack(side="right", padx=(10, 0))
        ctk.CTkButton(
            search_frame, text="🔍 جستجو", command=self.load_doctors,
            fg_color=COLORS["success"], hover_color=COLORS["success_hover"], font=FONT_BOLD
        ).pack(side="right")

        # ---- کارت فرم ----
        form_card = ctk.CTkFrame(self, corner_radius=15, fg_color=COLORS["card_bg"])
        form_card.pack(fill="x", padx=20, pady=10)
        ctk.CTkLabel(form_card, text="فرم ثبت پزشک جدید", font=FONT_BOLD, text_color=COLORS["secondary"]).pack(pady=(10, 5))

        # ---- فرم راست‌چپ کلاسیک (انتری قبل از لیبل) ----
        fields_frame = ctk.CTkFrame(form_card, fg_color="transparent")
        fields_frame.pack(padx=20, pady=10, fill="x")

        fields = [
            (":نام", "name"),
            (":تخصص", "specialty"),
            (":شماره نظام پزشکی", "medical_license"),
            (":تلفن", "phone"),
            (":بخش", "department")
        ]

        self.entries = {}

        for i, (label_text, key) in enumerate(fields):
            row = i // 2
            col = i % 2

            # اینجا برعکس شده: اول Entry، بعد Label
            entry_col = col * 2
            label_col = col * 2 + 1

            # انتری (سمت راست)
            entry = ctk.CTkEntry(fields_frame, width=200, font=FONT, justify="right")
            entry.grid(row=row, column=entry_col, padx=5, pady=8, sticky="e")

            # لیبل (سمت چپ انتری)
            label = ctk.CTkLabel(fields_frame, text=label_text + "", font=("Tahoma", 13, 'bold'), anchor="w")
            label.grid(row=row, column=label_col, padx=5, pady=8, sticky="w")

            self.entries[key] = entry

        # تنظیم ستون‌ها برای تراز شدن فرم
        for i in range(4):
            fields_frame.grid_columnconfigure(i, weight=1)







        # ---- دکمه‌ها ----
        btn_frame = ctk.CTkFrame(form_card, fg_color="transparent")
        btn_frame.pack(pady=10)
        for text, cmd, color, hover in [
            ("افزودن", self.add_doctor, COLORS["success"], COLORS["success_hover"]),
            ("ویرایش", self.update_doctor, COLORS["secondary"], COLORS["secondary_hover"]),
            ("حذف", self.delete_doctor, COLORS["danger"], COLORS["danger_hover"]),
            ("پاک کردن", self.clear_form, "#6c757d", "#5a6268")
        ]:
            ctk.CTkButton(
                btn_frame, text=text, command=cmd,
                fg_color=color, hover_color=hover,
                font=FONT_BOLD, width=100, height=35
            ).pack(side="right", padx=8)

        # ---- جدول پزشکان ----
        table_card = ctk.CTkFrame(self, corner_radius=15, fg_color=COLORS["card_bg"])
        table_card.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        ctk.CTkLabel(table_card, text="لیست پزشکان", font=FONT_BOLD, text_color=COLORS["secondary"]).pack(pady=(10, 5))

        tree_frame = ctk.CTkFrame(table_card, fg_color="transparent")
        tree_frame.pack(fill="both", expand=True, padx=15, pady=10)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview",
            background="#2a2d2e" if ctk.get_appearance_mode() == "Dark" else "white",
            foreground="white" if ctk.get_appearance_mode() == "Dark" else "black",
            rowheight=25, fieldbackground="#2a2d2e" if ctk.get_appearance_mode() == "Dark" else "white",
            font=FONT
        )
        style.configure("Treeview.Heading", background=COLORS["secondary"], foreground="white", font=FONT_BOLD)
        style.map("Treeview", background=[('selected', COLORS["primary"])])

        # ستون‌ها از راست به چپ
        columns = ("department", "phone", "medical_license", "specialty", "name", "id")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=12)

        headings = {
            "id": "شناسه",
            "name": "نام",
            "specialty": "تخصص",
            "medical_license": "شماره نظام پزشکی",
            "phone": "تلفن",
            "department": "بخش"
        }

        for col in columns:
            self.tree.heading(col, text=headings[col], anchor="center")
            self.tree.column(col, width=130, anchor="center")

        self.tree.pack(side="right", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="left", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        self.load_doctors()

    def on_closing(self):
        if self.parent_window:
            self.parent_window.deiconify()
        self.destroy()

    def load_doctors(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        db = SessionLocal()
        service = DoctorService(db)
        try:
            doctors = service.get_all_doctors()
            query = self.search_var.get().strip().lower()
            for d in doctors:
                if query and not (query in d.name.lower() or query in d.specialty.lower()):
                    continue
                # پر شدن جدول از راست به چپ
                self.tree.insert("", "end", values=(d.department, d.phone, d.medical_license, d.specialty, d.name, d.id))
        finally:
            db.close()

    def get_form_data(self):
        return {k: v.get().strip() for k, v in self.entries.items()}

    def add_doctor(self):
        try:
            data = self.get_form_data()
            if not all(data.values()):
                raise ValueError("لطفاً تمام فیلدها را پر کنید!")
            db = SessionLocal()
            service = DoctorService(db)
            service.create_doctor(data)
            db.close()
            self.load_doctors()
            self.clear_form()
            messagebox.showinfo("موفقیت", "پزشک با موفقیت اضافه شد!")
        except Exception as e:
            messagebox.showerror("خطا", str(e))

    def update_doctor(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("هشدار", "لطفاً یک پزشک را انتخاب کنید!")
            return
        try:
            doctor_id = self.tree.item(selected[0])["values"][-1]
            data = self.get_form_data()
            db = SessionLocal()
            service = DoctorService(db)
            service.update_doctor(doctor_id, data)
            db.close()
            self.load_doctors()
            messagebox.showinfo("موفقیت", "اطلاعات پزشک به‌روز شد!")
        except Exception as e:
            messagebox.showerror("خطا", str(e))

    def delete_doctor(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("هشدار", "لطفاً یک پزشک را انتخاب کنید!")
            return
        if messagebox.askyesno("تأیید", "آیا مطمئن هستید؟"):
            doctor_id = self.tree.item(selected[0])["values"][-1]
            try:
                db = SessionLocal()
                service = DoctorService(db)
                service.delete_doctor(doctor_id)
                db.close()
                self.load_doctors()
                messagebox.showinfo("موفقیت", "پزشک حذف شد!")
            except Exception as e:
                messagebox.showerror("خطا", str(e))

    def on_select(self, event):
        selected = self.tree.selection()
        if selected:
            values = self.tree.item(selected[0])["values"]
            mapped_keys = ["department", "phone", "medical_license", "specialty", "name"]
            for i, key in enumerate(reversed(mapped_keys)):
                self.entries[key].delete(0, "end")
                self.entries[key].insert(0, values[4 - i])

    def clear_form(self):
        for entry in self.entries.values():
            entry.delete(0, "end")
