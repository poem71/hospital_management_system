from sqlalchemy.orm import Session
from models.doctor import Doctor

class DoctorService:
    def __init__(self, db: Session):
        self.db = db

    def create_doctor(self, data: dict):
        doctor = Doctor(**data)
        self.db.add(doctor)
        self.db.commit()
        self.db.refresh(doctor)
        return doctor

    def get_all_doctors(self):
        return self.db.query(Doctor).all()

    def update_doctor(self, doctor_id: int, data: dict):
        doctor = self.db.query(Doctor).filter(Doctor.id == doctor_id).first()
        if not doctor:
            raise ValueError("پزشک یافت نشد!")
        for key, value in data.items():
            setattr(doctor, key, value)
        self.db.commit()
        return doctor

    def delete_doctor(self, doctor_id: int):
        doctor = self.db.query(Doctor).filter(Doctor.id == doctor_id).first()
        if doctor:
            self.db.delete(doctor)
            self.db.commit()