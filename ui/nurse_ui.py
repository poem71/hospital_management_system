# ui/nurse_ui.py
import customtkinter as ctk
from tkinter import ttk, messagebox
from services.nurse_service import NurseService
from config.database import SessionLocal
from ui.theme import COLORS, FONT, FONT_BOLD, HEADER_FONT


class NurseWindow(ctk.CTkToplevel):
    def __init__(self, user, parent_window=None):
        super().__init__()
        self.user = user
        self.parent_window = parent_window
        self.title("مدیریت پرستاران")
        self.geometry("900x650")
        self.minsize(800, 600)
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

        # سربرگ
        header_frame = ctk.CTkFrame(self, height=60, fg_color=COLORS["accent"])
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)
        ctk.CTkLabel(
            header_frame,
            text="👩‍⚕️ مدیریت پرستاران",
            font=HEADER_FONT,
            text_color="white",
            anchor="e"
        ).pack(pady=15)

        # نوار جستجو
        search_frame = ctk.CTkFrame(self)
        search_frame.pack(fill="x", padx=20, pady=(15, 10))
        ctk.CTkLabel(search_frame, text=":جستجو (نام یا بخش)", font=FONT).pack(side="right", padx=(10, 0))
        self.search_var = ctk.StringVar()
        ctk.CTkEntry(search_frame, textvariable=self.search_var, width=250, font=FONT, justify="right").pack(side="right", padx=(10, 0))
        ctk.CTkButton(
            search_frame,
            text="🔍 جستجو",
            command=self.load_nurses,
            fg_color=COLORS["success"],
            hover_color=COLORS["success_hover"],
            font=FONT_BOLD
        ).pack(side="right")

        # فرم ثبت پرستار
        form_card = ctk.CTkFrame(self, corner_radius=15, fg_color=COLORS["card_bg"])
        form_card.pack(fill="x", padx=20, pady=10)
        ctk.CTkLabel(
            form_card,
            text="فرم ثبت پرستار جدید",
            font=FONT_BOLD,
            text_color=COLORS["accent"],
            anchor="center"
        ).pack(pady=(10, 5), anchor="center")

        # فیلدها (به صورت دو ردیف و دو ستون منظم)
        fields_frame = ctk.CTkFrame(form_card, fg_color="transparent")
        fields_frame.pack(padx=20, pady=10, fill="x")

        # ---- ردیف اول ----
        name_label = ctk.CTkLabel(fields_frame, text=":نام", font=("Tahoma", 13, 'bold'))
        name_label.grid(row=0, column=3, sticky="e", padx=(10), pady=10)
        self.name_entry = ctk.CTkEntry(fields_frame, width=200, font=FONT, justify="right")
        self.name_entry.grid(row=0, column=3, padx=(0, 20), pady=10)

        dept_label = ctk.CTkLabel(fields_frame, text=":بخش", font=("Tahoma", 13, 'bold'))
        dept_label.grid(row=0, column=1, sticky="e", padx=(10, 5), pady=10)
        self.dept_entry = ctk.CTkEntry(fields_frame, width=200, font=FONT, justify="right")
        self.dept_entry.grid(row=0, column=1, padx=(0, 20), pady=10)

        # ---- ردیف دوم ----
        shift_label = ctk.CTkLabel(fields_frame, text=":شیفت", font=("Tahoma", 13, 'bold'))
        shift_label.grid(row=1, column=3, sticky="e", padx=(10, 5), pady=10)
        self.shift_var = ctk.StringVar(value="صبح")
        shift_menu = ctk.CTkOptionMenu(
            fields_frame,
            variable=self.shift_var,
            values=["صبح", "عصر", "شب"],
            font=FONT,
            dropdown_font=FONT,
            width=200
        )
        shift_menu.grid(row=1, column=3, padx=(0, 20), pady=10)

        phone_label = ctk.CTkLabel(fields_frame, text=":تلفن", font=("Tahoma", 13, 'bold'))
        phone_label.grid(row=1, column=1, sticky="e", padx=(10, 5), pady=10)
        self.phone_entry = ctk.CTkEntry(fields_frame, width=200, font=FONT, justify="right")
        self.phone_entry.grid(row=1, column=1, padx=(0, 20), pady=10)

        # تنظیم چینش از راست به چپ
        fields_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        # دکمه‌ها
        btn_frame = ctk.CTkFrame(form_card, fg_color="transparent")
        btn_frame.pack(pady=10)

        for text, color, cmd in [
            ("افزودن", COLORS["success"], self.add_nurse),
            ("ویرایش", COLORS["accent"], self.update_nurse),
            ("حذف", COLORS["danger"], self.delete_nurse),
            ("پاک کردن", "#6c757d", self.clear_form)
        ]:
            ctk.CTkButton(
                btn_frame,
                text=text,
                command=cmd,
                fg_color=color,
                hover_color=color,
                font=FONT_BOLD,
                width=100,
                height=35
            ).pack(side="right", padx=8)

        # جدول
        table_card = ctk.CTkFrame(self, corner_radius=15, fg_color=COLORS["card_bg"])
        table_card.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        ctk.CTkLabel(
            table_card,
            text="لیست پرستاران",
            font=FONT_BOLD,
            text_color=COLORS["accent"],
            anchor="e"
        ).pack(pady=(10, 5), anchor="e")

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
        style.configure("Treeview.Heading", background=COLORS["accent"], foreground="white", font=FONT_BOLD)
        style.map("Treeview", background=[('selected', COLORS["primary"])])

        # ستون‌ها از راست به چپ
        columns = ("تلفن", "شیفت", "بخش", "نام", "id")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=12)

        for col in columns:
            self.tree.heading(col, text=col, anchor="center")
            self.tree.column(col, width=150, anchor="center")

        self.tree.pack(side="right", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="left", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        self.load_nurses()

    # ---------- توابع ----------
    def on_closing(self):
        if self.parent_window:
            self.parent_window.deiconify()
        self.destroy()

    def load_nurses(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        db = SessionLocal()
        service = NurseService(db)
        try:
            nurses = service.get_all_nurses()
            query = self.search_var.get().strip().lower()
            for n in nurses:
                if query and not (query in n.name.lower() or query in n.department.lower()):
                    continue
                # ترتیب معکوس برای راست‌چین
                self.tree.insert("", "end", values=(n.phone, n.shift, n.department, n.name, n.id))
        finally:
            db.close()

    def add_nurse(self):
        try:
            data = {
                "name": self.name_entry.get().strip(),
                "department": self.dept_entry.get().strip(),
                "shift": self.shift_var.get(),
                "phone": self.phone_entry.get().strip()
            }
            if not all([data["name"], data["department"], data["phone"]]):
                raise ValueError("لطفاً فیلدهای اجباری را پر کنید!")
            db = SessionLocal()
            service = NurseService(db)
            service.create_nurse(data)
            db.close()
            self.load_nurses()
            self.clear_form()
            messagebox.showinfo("موفقیت", "پرستار با موفقیت اضافه شد!")
        except Exception as e:
            messagebox.showerror("خطا", str(e))

    def update_nurse(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("هشدار", "لطفاً یک پرستار را انتخاب کنید!")
            return
        try:
            nurse_id = self.tree.item(selected[0])["values"][-1]  # چون جدول راست‌چینه
            data = {
                "name": self.name_entry.get().strip(),
                "department": self.dept_entry.get().strip(),
                "shift": self.shift_var.get(),
                "phone": self.phone_entry.get().strip()
            }
            db = SessionLocal()
            service = NurseService(db)
            service.update_nurse(nurse_id, data)
            db.close()
            self.load_nurses()
            messagebox.showinfo("موفقیت", "اطلاعات پرستار به‌روز شد!")
        except Exception as e:
            messagebox.showerror("خطا", str(e))

    def delete_nurse(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("هشدار", "لطفاً یک پرستار را انتخاب کنید!")
            return
        if messagebox.askyesno("تأیید", "آیا مطمئن هستید؟"):
            nurse_id = self.tree.item(selected[0])["values"][-1]
            try:
                db = SessionLocal()
                service = NurseService(db)
                service.delete_nurse(nurse_id)
                db.close()
                self.load_nurses()
                messagebox.showinfo("موفقیت", "پرستار حذف شد!")
            except Exception as e:
                messagebox.showerror("خطا", str(e))

    def on_select(self, event):
        selected = self.tree.selection()
        if selected:
            values = self.tree.item(selected[0])["values"]
            # چون ترتیب ستون‌ها برعکسه
            self.phone_entry.delete(0, "end")
            self.phone_entry.insert(0, values[0])
            self.shift_var.set(values[1])
            self.dept_entry.delete(0, "end")
            self.dept_entry.insert(0, values[2])
            self.name_entry.delete(0, "end")
            self.name_entry.insert(0, values[3])

    def clear_form(self):
        self.name_entry.delete(0, "end")
        self.dept_entry.delete(0, "end")
        self.shift_var.set("صبح")
        self.phone_entry.delete(0, "end")