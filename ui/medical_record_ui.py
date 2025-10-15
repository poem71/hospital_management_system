# ui/medical_record_ui.py
import customtkinter as ctk
from tkinter import ttk, messagebox
from datetime import datetime
from services.medical_record_service import MedicalRecordService
from services.patient_service import PatientService
from config.database import SessionLocal
from ui.theme import COLORS, FONT, FONT_BOLD, HEADER_FONT


class MedicalRecordWindow(ctk.CTkToplevel):
    def __init__(self, user, parent_window=None):
        super().__init__()
        self.user = user
        self.parent_window = parent_window
        self.title("پرونده‌های پزشکی")
        self.geometry("950x650")
        self.minsize(850, 600)
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

        # بارگذاری لیست بیماران
        db = SessionLocal()
        patient_service = PatientService(db)
        self.patients = patient_service.get_all_patients()
        db.close()
        self.patient_dict = {f"{p.first_name} {p.last_name} (ID: {p.id})": p.id for p in self.patients}

        header_frame = ctk.CTkFrame(self, height=60, fg_color="#7B68EE")
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)
        ctk.CTkLabel(header_frame, text="📋 پرونده‌های پزشکی", font=HEADER_FONT, text_color="white").pack(pady=15)

        # ---- فرم ثبت پرونده ----
        form_card = ctk.CTkFrame(self, corner_radius=15, fg_color=COLORS["card_bg"])
        form_card.pack(fill="x", padx=20, pady=10)
        ctk.CTkLabel(form_card, text="فرم ثبت پرونده جدید", font=FONT_BOLD, text_color="#7B68EE").pack(pady=(10, 5))

        fields_frame = ctk.CTkFrame(form_card, fg_color="transparent")
        fields_frame.pack(padx=20, pady=10, fill="x")

        # ---- لیست بیماران ----
        ctk.CTkLabel(fields_frame, text=":بیمار", font=FONT).grid(row=0, column=1, padx=5, pady=8, sticky="e")
        self.patient_var = ctk.StringVar()
        patient_menu = ctk.CTkOptionMenu(
            fields_frame, variable=self.patient_var,
            values=list(self.patient_dict.keys()) or ["هیچ بیماری وجود ندارد"],
            font=FONT, dropdown_font=FONT
        )
        patient_menu.grid(row=0, column=0, padx=10, pady=8)

        # ---- تاریخ بستری ----
        ctk.CTkLabel(fields_frame, text=":تاریخ بستری (YYYY-MM-DD)", font=FONT).grid(row=0, column=3, padx=5, pady=8,
                                                                                     sticky="e")
        self.date_entry = ctk.CTkEntry(fields_frame, width=120, font=FONT, justify="right")
        self.date_entry.grid(row=0, column=2, padx=10, pady=8)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))

        # ---- تشخیص و داروها ----
        ctk.CTkLabel(fields_frame, text=":تشخیص", font=FONT).grid(row=1, column=1, padx=5, pady=8, sticky="e")
        self.diagnosis_entry = ctk.CTkEntry(fields_frame, width=300, font=FONT, justify="right")
        self.diagnosis_entry.grid(row=1, column=0, columnspan=1, padx=10, pady=8)

        ctk.CTkLabel(fields_frame, text=":داروهای تجویزی", font=FONT).grid(row=2, column=1, padx=5, pady=8, sticky="e")
        self.meds_entry = ctk.CTkEntry(fields_frame, width=300, font=FONT, justify="right")
        self.meds_entry.grid(row=2, column=0, columnspan=1, padx=10, pady=8)

        # ---- وضعیت ترخیص ----
        ctk.CTkLabel(fields_frame, text=":وضعیت ترخیص", font=FONT).grid(row=1, column=3, padx=5, pady=8, sticky="e")
        self.status_var = ctk.StringVar(value="بستری")
        status_menu = ctk.CTkOptionMenu(
            fields_frame, variable=self.status_var,
            values=["بستری", "ترخیص شده"],
            font=FONT, dropdown_font=FONT
        )
        status_menu.grid(row=1, column=2, padx=10, pady=8)

        # تنظیم ستون‌ها
        for i in range(4):
            fields_frame.grid_columnconfigure(i, weight=1)

        # ---- دکمه‌ها ----
        btn_frame = ctk.CTkFrame(form_card, fg_color="transparent")
        btn_frame.pack(pady=10)
        btns = [
            ("حذف", self.delete_record, COLORS["danger"], COLORS["danger_hover"]),
            ("ویرایش", self.update_record, "#7B68EE", "#6A5AD7"),
            ("افزودن", self.add_record, COLORS["success"], COLORS["success_hover"]),
        ]
        for text, cmd, fg, hover in btns:
            ctk.CTkButton(btn_frame, text=text, command=cmd, fg_color=fg, hover_color=hover,
                          font=FONT_BOLD, width=100, height=35).pack(side="left", padx=8)

        # ---- جدول پرونده‌ها ----
        table_card = ctk.CTkFrame(self, corner_radius=15, fg_color=COLORS["card_bg"])
        table_card.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        ctk.CTkLabel(table_card, text="لیست پرونده‌ها", font=FONT_BOLD, text_color="#7B68EE").pack(pady=(10, 5))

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
        style.configure("Treeview.Heading", background="#7B68EE", foreground="white", font=FONT_BOLD)
        style.map("Treeview", background=[('selected', COLORS["primary"])])

        # ستون‌ها از راست به چپ
        columns = ("وضعیت", "داروها", "تشخیص", "تاریخ بستری", "بیمار", "id")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=12)
        for col in columns:
            self.tree.heading(col, text=col, anchor="center")
            self.tree.column(col, width=140, anchor="center")

        self.tree.pack(side="right", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="left", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        self.load_records()

    # ---------------- توابع CRUD ----------------
    def on_closing(self):
        if self.parent_window:
            self.parent_window.deiconify()
        self.destroy()

    def load_records(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        db = SessionLocal()
        service = MedicalRecordService(db)
        try:
            records = service.get_all_records()
            for r in records:
                patient_name = next((f"{p.first_name} {p.last_name}" for p in self.patients if p.id == r.patient_id),
                                    "نامشخص")
                # برای نمایش تاریخ، از str استفاده می‌کنیم
                admission_date_str = r.admission_date.strftime("%Y-%m-%d") if r.admission_date else ""
                self.tree.insert("", "end", values=(
                    r.discharge_status, r.prescribed_medications, r.diagnosis,
                    admission_date_str, patient_name, r.id
                ))
        finally:
            db.close()

    def get_form_data(self):
        patient_display = self.patient_var.get()
        if not patient_display or patient_display not in self.patient_dict:
            raise ValueError("لطفاً یک بیمار معتبر انتخاب کنید!")

        date_str = self.date_entry.get().strip()
        try:
            # تبدیل رشته به شیء date
            admission_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            raise ValueError("فرمت تاریخ نامعتبر است! باید YYYY-MM-DD باشد.")

        return {
            "patient_id": self.patient_dict[patient_display],
            "admission_date": admission_date,  # حالا شیء date است
            "diagnosis": self.diagnosis_entry.get().strip(),
            "prescribed_medications": self.meds_entry.get().strip(),
            "discharge_status": self.status_var.get()
        }

    def add_record(self):
        try:
            data = self.get_form_data()
            if not all([data["diagnosis"], data["prescribed_medications"]]):
                raise ValueError("تشخیص و داروها اجباری هستند!")
            db = SessionLocal()
            service = MedicalRecordService(db)
            service.create_record(data)
            db.close()
            self.load_records()
            messagebox.showinfo("موفقیت", "پرونده پزشکی اضافه شد!")
        except Exception as e:
            messagebox.showerror("خطا", str(e))

    def update_record(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("هشدار", "لطفاً یک پرونده را انتخاب کنید!")
            return
        try:
            record_id = self.tree.item(selected[0])["values"][-1]
            data = self.get_form_data()
            db = SessionLocal()
            service = MedicalRecordService(db)
            service.update_record(record_id, data)
            db.close()
            self.load_records()
            messagebox.showinfo("موفقیت", "پرونده به‌روز شد!")
        except Exception as e:
            messagebox.showerror("خطا", str(e))

    def delete_record(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("هشدار", "لطفاً یک پرونده را انتخاب کنید!")
            return
        if messagebox.askyesno("تأیید", "آیا مطمئن هستید؟"):
            record_id = self.tree.item(selected[0])["values"][-1]
            try:
                db = SessionLocal()
                service = MedicalRecordService(db)
                service.delete_record(record_id)
                db.close()
                self.load_records()
                messagebox.showinfo("موفقیت", "پرونده حذف شد!")
            except Exception as e:
                messagebox.showerror("خطا", str(e))

    def on_select(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        values = self.tree.item(selected[0])["values"]

        # پیدا کردن نمایش بیمار
        patient_name = values[4]
        for display, pid in self.patient_dict.items():
            if patient_name in display:
                self.patient_var.set(display)
                break

        self.date_entry.delete(0, "end")
        self.date_entry.insert(0, values[3])
        self.diagnosis_entry.delete(0, "end")
        self.diagnosis_entry.insert(0, values[2])
        self.meds_entry.delete(0, "end")
        self.meds_entry.insert(0, values[1])
        self.status_var.set(values[0])