# services/medical_record_service.py
from typing import Dict, Any

from sqlalchemy.orm import Session
from models.medical_record import MedicalRecord

class MedicalRecordService:
    def __init__(self, db: Session):
        self.db = db

    def create_record(self,  data: Dict[str, Any]):
        record = MedicalRecord(**data)
        self.db.add(record)
        self.db.commit()
        self.db.refresh(record)
        return record

    def get_all_records(self):
        return self.db.query(MedicalRecord).all()

    def update_record(self, record_id: int,  data: Dict[str, Any]):
        record = self.db.query(MedicalRecord).filter(MedicalRecord.id == record_id).first()
        if not record:
            raise ValueError("پرونده یافت نشد!")
        for key, value in data.items():
            if hasattr(record, key):
                setattr(record, key, value)
        self.db.commit()
        self.db.refresh(record)
        return record

    def delete_record(self, record_id: int):
        record = self.db.query(MedicalRecord).filter(MedicalRecord.id == record_id).first()
        if record:
            self.db.delete(record)
            self.db.commit()