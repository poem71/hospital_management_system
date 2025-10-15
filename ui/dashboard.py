# ui/dashboard.py
import customtkinter as ctk
from ui.theme import COLORS, HEADER_FONT, FONT_BOLD

class DashboardWindow(ctk.CTk):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.title("سیستم مدیریت بیمارستان - داشبورد")
        self.geometry("1000x700")
        self.minsize(900, 600)

        header_frame = ctk.CTkFrame(self, height=80, fg_color=COLORS["primary"])
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)
        ctk.CTkLabel(
            header_frame,
            text=f"🏥 سیستم مدیریت بیمارستان | خوش آمدید، {user.username} ({user.role})",
            font=HEADER_FONT,
            text_color="white"
        ).pack(pady=20)

        main_frame = ctk.CTkFrame(self, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=30, pady=20)

        ctk.CTkLabel(main_frame, text="ماژول‌های سیستم", font=HEADER_FONT, text_color=COLORS["primary"]).pack(pady=(0, 20))

        cards_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        cards_frame.pack(fill="both", expand=True)

        modules = [
            ("👤 مدیریت بیماران", self.open_patients, COLORS["primary"]),
            ("👨‍⚕️ مدیریت پزشکان", self.open_doctors, COLORS["secondary"]),
            ("👩‍⚕️ مدیریت پرستاران", self.open_nurses, COLORS["accent"]),
            ("🏢 مدیریت بخش‌ها", self.open_departments, "#4A90E2"),
            ("📋 پرونده‌های پزشکی", self.open_medical_records, "#7B68EE"),
            ("🚪 خروج از حساب", self.logout, COLORS["danger"])
        ]

        row, col = 0, 0
        for text, command, color in modules:
            hover_color = {
                COLORS["primary"]: COLORS["primary_hover"],
                COLORS["secondary"]: COLORS["secondary_hover"],
                COLORS["accent"]: COLORS["accent_hover"],
                "#4A90E2": "#3A7BC8",
                "#7B68EE": "#6A5AD7",
                COLORS["danger"]: COLORS["danger_hover"]
            }.get(color, "#555555")

            btn = ctk.CTkButton(
                cards_frame,
                text=text,
                command=command,
                width=220,
                height=60,
                font=HEADER_FONT,
                fg_color=color,
                hover_color=hover_color,
                corner_radius=12,
                text_color="white"
            )
            btn.grid(row=row, column=col, padx=15, pady=15, sticky="nsew")
            col += 1
            if col == 3:
                col = 0
                row += 1

        for i in range(3):
            cards_frame.grid_columnconfigure(i, weight=1)

    def open_patients(self):
        self.withdraw()
        from ui.patient_ui import PatientWindow
        PatientWindow(self.user, self).mainloop()

    def open_doctors(self):
        self.withdraw()
        from ui.doctor_ui import DoctorWindow
        DoctorWindow(self.user, self).mainloop()

    def open_nurses(self):
        self.withdraw()
        from ui.nurse_ui import NurseWindow
        NurseWindow(self.user, self).mainloop()

    def open_departments(self):
        self.withdraw()
        from ui.department_ui import DepartmentWindow
        DepartmentWindow(self.user, self).mainloop()

    def open_medical_records(self):
        self.withdraw()
        from ui.medical_record_ui import MedicalRecordWindow
        MedicalRecordWindow(self.user, self).mainloop()

    def logout(self):
        self.destroy()
        from ui.login_window import LoginWindow
        LoginWindow().mainloop()