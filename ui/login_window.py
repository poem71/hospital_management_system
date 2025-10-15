# ui/login_window.py
import customtkinter as ctk
from tkinter import messagebox
from services.user_service import UserService
from config.database import SessionLocal
from ui.theme import COLORS, HEADER_FONT, FONT, FONT_BOLD

class LoginWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("ورود به سیستم")
        self.geometry("700x600")
        self.resizable(False, False)

        # === پس‌زمینه ===
        bg_frame = ctk.CTkFrame(self, fg_color=COLORS["primary"])
        bg_frame.pack(fill="both", expand=True)

        # === کارت ورود ===
        login_card = ctk.CTkFrame(bg_frame, width=400, height=450, corner_radius=20, fg_color="white")
        login_card.place(relx=0.5, rely=0.5, anchor="center")
        login_card.pack_propagate(False)

        ctk.CTkLabel(login_card, text="🏥 ورود به سیستم", font=HEADER_FONT, text_color=COLORS["primary"]).pack(pady=(30, 20))

        # فیلدها
        ctk.CTkLabel(login_card, text=":نام کاربری", font=("Tahoma", 13, 'bold'), text_color="gray").pack(pady=(10, 0))
        self.username_entry = ctk.CTkEntry(
            login_card,
            height=40,
            font=FONT,
            corner_radius=8,
            placeholder_text="نام کاربری خود را وارد کنید",
            justify="center",

        )
        self.username_entry.pack(pady=(5, 10), padx=40, fill="x")

        ctk.CTkLabel(login_card, text=":رمز عبور", font=("Tahoma", 13, 'bold'), text_color="gray").pack(pady=(10, 0))
        self.password_entry = ctk.CTkEntry(
            login_card,
            height=40,
            font=FONT,
            corner_radius=8,
            show="*",
            placeholder_text="رمز عبور خود را وارد کنید",
            justify = "center",
        )
        self.password_entry.pack(pady=(5, 10), padx=40, fill="x")

        # دکمه ورود
        # در متد __init__ فایل login_window.py
        ctk.CTkButton(
            login_card,
            text="🔑 ورود",
            command=self.login,
            height=40,
            font=("Tahoma", 15, 'bold'),
            fg_color="#5D8AA8",
            hover_color="#4A6E87",
            corner_radius=10
        ).pack(pady=20, padx=40, fill="x")

        # لینک ثبت‌نام
        signup_frame = ctk.CTkFrame(login_card, fg_color="transparent")
        signup_frame.pack(pady=(10, 30))
        ctk.CTkLabel(signup_frame, text="حساب کاربری ندارید؟", font=FONT, text_color="gray").pack(side="left")
        ctk.CTkButton(
            signup_frame,
            text="ثبت‌نام",
            command=self.open_register,  # ✅ این متد هم باید وجود داشته باشد
            fg_color="#5D8AA8",
            hover_color="#4A6E87",
            text_color=COLORS["primary"],
            font=FONT_BOLD,
        ).pack(side="left")

    def _darken_color(self, hex_color: str) -> str:
        """تیره‌تر کردن رنگ به‌صورت ایمن برای CustomTkinter"""
        # حذف # اگر وجود دارد
        hex_color = hex_color.lstrip('#')

        # مطمئن شوید طول دقیقاً 6 کاراکتر است
        if len(hex_color) != 6:
            return "#5D8AA8"  # رنگ پیش‌فرض ایمن

        try:
            # تبدیل به RGB
            r = int(hex_color[0:2], 16)
            g = int(hex_color[2:4], 16)
            b = int(hex_color[4:6], 16)

            # تیره‌تر کردن (80% از مقدار اصلی)
            r = max(0, min(255, int(r * 0.8)))
            g = max(0, min(255, int(g * 0.8)))
            b = max(0, min(255, int(b * 0.8)))

            # بازگشت به فرمت HEX
            return f"#{r:02x}{g:02x}{b:02x}"
        except ValueError:
            return "#5D8AA8"  # رنگ پیش‌فرض در صورت خطا

    # ✅ متد ورود — حتماً باید وجود داشته باشد
    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        if not username or not password:
            messagebox.showwarning("هشدار", "لطفاً نام کاربری و رمز عبور را وارد کنید!")
            return

        db = SessionLocal()
        user_service = UserService(db)
        user = user_service.authenticate(username, password)
        db.close()

        if user:
            self.destroy()
            from ui.dashboard import DashboardWindow
            app = DashboardWindow(user)
            app.mainloop()
        else:
            messagebox.showerror("خطا", "نام کاربری یا رمز عبور اشتباه است!")

    # ✅ متد ثبت‌نام — حتماً باید وجود داشته باشد
    def open_register(self):
        from ui.register_window import RegisterWindow
        self.withdraw()  # پنجره فعلی را مخفی کن
        register_window = RegisterWindow(self)
        register_window.mainloop()