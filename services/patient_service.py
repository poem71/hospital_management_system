from sqlalchemy.orm import Session
from models.patient import Patient

class PatientService:
    def __init__(self, db: Session):
        self.db = db

    def create_patient(self, data: dict):
        patient = Patient(**data)
        self.db.add(patient)
        self.db.commit()
        self.db.refresh(patient)
        return patient

    def get_all_patients(self):
        return self.db.query(Patient).all()

    def update_patient(self, patient_id: int, data: dict):
        patient = self.db.query(Patient).filter(Patient.id == patient_id).first()
        if not patient:
            raise ValueError("بیمار یافت نشد!")
        for key, value in data.items():
            setattr(patient, key, value)
        self.db.commit()
        return patient

    def delete_patient(self, patient_id: int):
        patient = self.db.query(Patient).filter(Patient.id == patient_id).first()
        if patient:
            self.db.delete(patient)
            self.db.commit()