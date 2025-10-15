# ui/patient_ui.py
import customtkinter as ctk
from tkinter import ttk, messagebox
from services.patient_service import PatientService
from config.database import SessionLocal
from utils.validators import validate_national_id
from ui.theme import COLORS, FONT, FONT_BOLD, HEADER_FONT


class PatientWindow(ctk.CTkToplevel):
    def __init__(self, user, parent_window=None):
        super().__init__()
        self.user = user
        self.parent_window = parent_window
        self.title("مدیریت بیماران")
        self.geometry("1100x700")
        self.minsize(900, 600)
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

        # --- Header ---
        header_frame = ctk.CTkFrame(self, height=60, fg_color=COLORS["primary"])
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)
        ctk.CTkLabel(header_frame, text="👤 مدیریت بیماران", font=HEADER_FONT, text_color="white").pack(pady=15)

        # --- Search bar ---
        search_frame = ctk.CTkFrame(self)
        search_frame.pack(fill="x", padx=20, pady=(15, 10))
        ctk.CTkLabel(search_frame, text=":جستجو", font=FONT).pack(side="right", padx=(0, 10))
        self.search_var = ctk.StringVar()
        ctk.CTkEntry(search_frame, textvariable=self.search_var, width=300, font=FONT).pack(side="right", padx=(0, 10))
        ctk.CTkButton(
            search_frame, text="🔍 جستجو", command=self.load_patients,
            fg_color=COLORS["success"], hover_color=COLORS["success_hover"], font=FONT_BOLD
        ).pack(side="right")

        # --- Form Card ---
        form_card = ctk.CTkFrame(self, corner_radius=15, fg_color=COLORS["card_bg"])
        form_card.pack(fill="x", padx=20, pady=10)
        ctk.CTkLabel(form_card, text="فرم ثبت بیمار جدید", font=FONT_BOLD, text_color=COLORS["primary"]).pack(
            pady=(10, 5))

        # ---- فرم راست‌چپ (انتری قبل از لیبل) ----
        fields_frame = ctk.CTkFrame(form_card, fg_color="transparent")
        fields_frame.pack(padx=20, pady=10, fill="x")

        fields = [
            (":کدملی", "national_id"),
            (":نام خانوادگی", "last_name"),
            (":نام", "first_name"),
            (":سن", "age"),
            (":جنسیت", "gender"),
            (":تلفن", "phone"),
            (":آدرس", "address"),
            (":بخش بستری", "department"),
            (":پزشک معالج", "treating_doctor")
        ]
        self.entries = {}
        for i, (label, key) in enumerate(fields):
            row, col = divmod(i, 3)

            entry_col = col * 2
            label_col = col * 2 + 1

            if key == "gender":
                entry = ctk.CTkOptionMenu(fields_frame, values=["مرد", "زن"], font=FONT, dropdown_font=FONT)
                entry.set("مرد")
            else:
                entry = ctk.CTkEntry(fields_frame, width=160, font=FONT, justify="right")

            entry.grid(row=row, column=entry_col, padx=5, pady=8, sticky="e")

            label_widget = ctk.CTkLabel(fields_frame, text=label + "", font=FONT, anchor="w")
            label_widget.grid(row=row, column=label_col, padx=5, pady=8, sticky="w")

            self.entries[key] = entry

        # تنظیم تراز ستون‌ها برای ظاهر متقارن
        for i in range(6):
            fields_frame.grid_columnconfigure(i, weight=1)

        # --- Buttons ---
        btn_frame = ctk.CTkFrame(form_card, fg_color="transparent")
        btn_frame.pack(pady=10)
        buttons = [
            ("پاک کردن", self.clear_form, "#6c757d"),
            ("حذف", self.delete_patient, COLORS["danger"]),
            ("ویرایش", self.update_patient, COLORS["accent"]),
            ("افزودن", self.add_patient, COLORS["success"])

        ]
        for text, cmd, color in buttons:
            ctk.CTkButton(
                btn_frame, text=text, command=cmd,
                width=100, height=35, font=FONT_BOLD,
                fg_color=color,
                hover_color=COLORS.get(f"{text.split()[0].lower()}_hover",
                                       "#555555") if text != "پاک کردن" else "#5a6268"
            ).pack(side="left", padx=8)

        # ---- جدول بیماران ----
        table_card = ctk.CTkFrame(self, corner_radius=15, fg_color=COLORS["card_bg"])
        table_card.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        ctk.CTkLabel(table_card, text="لیست بیماران", font=FONT_BOLD, text_color=COLORS["primary"]).pack(pady=(10, 5))

        tree_frame = ctk.CTkFrame(table_card, fg_color="transparent")
        tree_frame.pack(fill="both", expand=True, padx=15, pady=10)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Treeview",
            background="#2a2d2e" if ctk.get_appearance_mode() == "Dark" else "white",
            foreground="white" if ctk.get_appearance_mode() == "Dark" else "black",
            rowheight=25,
            fieldbackground="#2a2d2e" if ctk.get_appearance_mode() == "Dark" else "white",
            font=FONT
        )
        style.configure("Treeview.Heading", background=COLORS["primary"], foreground="white", font=FONT_BOLD)
        style.map("Treeview", background=[('selected', COLORS["accent"])])

        # ستون‌ها از راست به چپ
        columns = (
            "treating_doctor", "department", "address", "phone",
            "gender", "age", "national_id", "last_name", "first_name", "id"
        )
        headings = {
            "id": "شناسه",
            "first_name": "نام",
            "last_name": "نام خانوادگی",
            "national_id": "کدملی",
            "age": "سن",
            "gender": "جنسیت",
            "phone": "تلفن",
            "address": "آدرس",
            "department": "بخش بستری",
            "treating_doctor": "پزشک معالج"
        }

        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=12)

        for col in columns:
            self.tree.heading(col, text=headings[col], anchor="center")
            self.tree.column(col, width=100, anchor="center")

        self.tree.pack(side="right", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="left", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        self.load_patients()

    # ---------- عملکردها ----------
    def on_closing(self):
        if self.parent_window:
            self.parent_window.deiconify()
        self.destroy()

    def load_patients(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        db = SessionLocal()
        service = PatientService(db)
        try:
            patients = service.get_all_patients()
            query = self.search_var.get().strip().lower()
            for p in patients:
                if query and not (
                        query in p.first_name.lower() or query in p.last_name.lower() or query in p.national_id):
                    continue
                self.tree.insert("", "end", values=(
                    p.treating_doctor, p.department, p.address, p.phone, p.gender,
                    p.age, p.national_id, p.last_name, p.first_name, p.id
                ))
        finally:
            db.close()

    def get_form_data(self):
        data = {}
        for key, widget in self.entries.items():
            if key == "age":
                try:
                    data[key] = int(widget.get())
                except ValueError:
                    raise ValueError("سن باید عدد باشد!")
            else:
                data[key] = widget.get().strip()
        return data

    def add_patient(self):
        try:
            data = self.get_form_data()
            if not all([data[k] for k in data if k != "address"]):
                raise ValueError("لطفاً فیلدهای اجباری را پر کنید!")
            if not validate_national_id(data["national_id"]):
                raise ValueError("کدملی معتبر نیست!")
            db = SessionLocal()
            service = PatientService(db)
            service.create_patient(data)
            db.close()
            self.load_patients()
            self.clear_form()
            messagebox.showinfo("موفقیت", "بیمار با موفقیت اضافه شد!")
        except Exception as e:
            messagebox.showerror("خطا", str(e))

    def update_patient(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("هشدار", "لطفاً یک بیمار را انتخاب کنید!")
            return
        try:
            values = self.tree.item(selected[0])["values"]
            patient_id = values[9]  # شناسه در ستون آخر است
            data = self.get_form_data()
            if not validate_national_id(data["national_id"]):
                raise ValueError("کدملی معتبر نیست!")
            db = SessionLocal()
            service = PatientService(db)
            service.update_patient(patient_id, data)
            db.close()
            self.load_patients()
            messagebox.showinfo("موفقیت", "اطلاعات بیمار به‌روز شد!")
        except Exception as e:
            messagebox.showerror("خطا", str(e))

    def delete_patient(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("هشدار", "لطفاً یک بیمار را انتخاب کنید!")
            return
        if messagebox.askyesno("تأیید", "آیا مطمئن هستید که می‌خواهید این بیمار را حذف کنید؟"):
            values = self.tree.item(selected[0])["values"]
            patient_id = values[9]
            try:
                db = SessionLocal()
                service = PatientService(db)
                service.delete_patient(patient_id)
                db.close()
                self.load_patients()
                messagebox.showinfo("موفقیت", "بیمار حذف شد!")
            except Exception as e:
                messagebox.showerror("خطا", str(e))

    def on_select(self, event):
        selected = self.tree.selection()
        if selected:
            values = self.tree.item(selected[0])["values"]

            self.entries["first_name"].delete(0, "end")
            self.entries["first_name"].insert(0, values[8])

            self.entries["last_name"].delete(0, "end")
            self.entries["last_name"].insert(0, values[7])

            self.entries["national_id"].delete(0, "end")
            self.entries["national_id"].insert(0, values[6])

            self.entries["age"].delete(0, "end")
            self.entries["age"].insert(0, str(values[5]))

            self.entries["gender"].set(values[4])

            self.entries["phone"].delete(0, "end")
            self.entries["phone"].insert(0, values[3])

            self.entries["address"].delete(0, "end")
            self.entries["address"].insert(0, values[2])

            self.entries["department"].delete(0, "end")
            self.entries["department"].insert(0, values[1])

            self.entries["treating_doctor"].delete(0, "end")
            self.entries["treating_doctor"].insert(0, values[0])

    def clear_form(self):
        for widget in self.entries.values():
            if isinstance(widget, ctk.CTkOptionMenu):
                widget.set("مرد")
            else:
                widget.delete(0, "end")
