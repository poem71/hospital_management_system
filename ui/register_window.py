# ui/register_window.py
import customtkinter as ctk
from tkinter import messagebox
from services.user_service import UserService
from config.database import SessionLocal
from ui.theme import COLORS, HEADER_FONT, FONT, FONT_BOLD

class RegisterWindow(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.title("ثبت‌نام")
        self.geometry("700x600")
        self.resizable(False, False)
        self.protocol("WM_DELETE_WINDOW", self.go_back)

        bg_frame = ctk.CTkFrame(self, fg_color=COLORS["secondary"])
        bg_frame.pack(fill="both", expand=True)

        reg_card = ctk.CTkFrame(bg_frame, width=400, height=500, corner_radius=20, fg_color="white")
        reg_card.place(relx=0.5, rely=0.5, anchor="center")
        reg_card.pack_propagate(False)

        ctk.CTkLabel(reg_card, text="📝 ثبت‌نام کاربر جدید", font=HEADER_FONT, text_color=COLORS["secondary"]).pack(pady=(25, 20))

        ctk.CTkLabel(reg_card, text=":نام کاربری", font=("Tahoma", 13, 'bold'), text_color="gray").pack(pady=(5, 0))
        self.username_entry = ctk.CTkEntry(reg_card, height=35, font=FONT, corner_radius=8, justify="center")
        self.username_entry.pack(pady=5, padx=30, fill="x")

        ctk.CTkLabel(reg_card, text=":رمز عبور", font=("Tahoma", 13, 'bold'), text_color="gray").pack(pady=(5, 0))
        self.password_entry = ctk.CTkEntry(reg_card, height=35, font=FONT, corner_radius=8, show="*", justify="center")
        self.password_entry.pack(pady=5, padx=30, fill="x")

        ctk.CTkLabel(reg_card, text=":تکرار رمز عبور", font=("Tahoma", 13, 'bold'), text_color="gray").pack(pady=(5, 0))
        self.password2_entry = ctk.CTkEntry(reg_card, height=35, font=FONT, corner_radius=8, show="*", justify="center")
        self.password2_entry.pack(pady=5, padx=30, fill="x")

        ctk.CTkLabel(reg_card, text=":نقش", font=("Tahoma", 13, 'bold'), text_color="gray").pack(pady=(10, 0))
        self.role_var = ctk.StringVar(value="nurse")
        role_menu = ctk.CTkOptionMenu(
            reg_card, variable=self.role_var,
            values=["admin", "doctor", "nurse"],
            font=("Tahoma", 13, 'bold'), dropdown_font=("Tahoma", 13, 'bold')
        )
        role_menu.pack(pady=5)

        ctk.CTkButton(
            reg_card, text="✅ ثبت‌نام", command=self.register,
            height=35, font=("Tahoma", 13, 'bold'),
            fg_color=COLORS["success"], hover_color=COLORS["success_hover"],
            corner_radius=8
        ).pack(pady=20, padx=30, fill="x")

        ctk.CTkButton(
            reg_card, text="بازگشت", command=self.go_back,
            fg_color="#6c757d", hover_color="#5a6268",
            font=FONT_BOLD, height=30
        ).pack(pady=(0, 20))

    def register(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        password2 = self.password2_entry.get()
        role = self.role_var.get()

        if not username or not password:
            messagebox.showwarning("هشدار", "لطفاً نام کاربری و رمز عبور را وارد کنید!")
            return
        if password != password2:
            messagebox.showerror("خطا", "رمزهای عبور مطابقت ندارند!")
            return

        try:
            db = SessionLocal()
            user_service = UserService(db)
            user_service.create_user(username, password, role)
            db.close()
            messagebox.showinfo("موفقیت", "کاربر با موفقیت ثبت‌نام شد!")
            self.destroy()
            self.parent.deiconify()
        except Exception as e:
            messagebox.showerror("خطا", str(e))

    def go_back(self):
        self.destroy()
        self.parent.deiconify()