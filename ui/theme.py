# ui/theme.py
import customtkinter as ctk

# رنگ‌های اصلی
PRIMARY = "#5D8AA8"      # آبی آسمانی
SECONDARY = "#6B8E23"    # سبز زیتونی
ACCENT = "#9370DB"       # بنفش ملایم
DANGER = "#FF6B6B"       # قرمز هشدار
SUCCESS = "#4CAF50"      # سبز موفقیت
WARNING = "#FFA726"      # نارنجی هشدار

# رنگ‌های hover (تیره‌تر شده دستی)
PRIMARY_HOVER = "#4A6E87"
SECONDARY_HOVER = "#55701C"
ACCENT_HOVER = "#7A5BB8"
DANGER_HOVER = "#E55A5A"
SUCCESS_HOVER = "#439A46"

COLORS = {
    "primary": PRIMARY,
    "secondary": SECONDARY,
    "accent": ACCENT,
    "danger": DANGER,
    "success": SUCCESS,
    "warning": WARNING,
    "primary_hover": PRIMARY_HOVER,
    "secondary_hover": SECONDARY_HOVER,
    "accent_hover": ACCENT_HOVER,
    "danger_hover": DANGER_HOVER,
    "success_hover": SUCCESS_HOVER,
    "card_bg": "#2B2B2B" if ctk.get_appearance_mode() == "Dark" else "#F0F0F0"
}

FONT = ("Tahoma", 13,)
FONT_BOLD = ("Tahoma", 13, "bold")
HEADER_FONT = ("Tahoma", 16, "bold")