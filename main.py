# main.py
import customtkinter as ctk
from config.database import init_db
from ui.login_window import LoginWindow

if __name__ == "__main__":
    # تنظیمات ظاهری را قبل از ساخت پنجره اعمال کنید
    ctk.set_appearance_mode("dark")  # یا "light"
    ctk.set_default_color_theme("blue")

    init_db()  # ایجاد دیتابیس اگر وجود ندارد

    app = LoginWindow()
    app.mainloop()  # ✅ حتماً mainloop() را فراموش نکنید