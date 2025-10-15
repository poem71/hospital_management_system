# services/nurse_service.py
from sqlalchemy.orm import Session
from models.nurse import Nurse
from typing import Dict, Any, List, Optional

class NurseService:
    def __init__(self, db: Session):
        self.db = db

    def create_nurse(self, data: Dict[str, Any]):
        nurse = Nurse(**data)
        self.db.add(nurse)
        self.db.commit()
        self.db.refresh(nurse)
        return nurse

    def get_all_nurses(self):
        return self.db.query(Nurse).all()

    def update_nurse(self, nurse_id: int, data: Dict[str, Any]):
        nurse = self.db.query(Nurse).filter(Nurse.id == nurse_id).first()
        if not nurse:
            raise ValueError("پرستار یافت نشد!")
        for key, value in data.items():
            if hasattr(nurse, key):
                setattr(nurse, key, value)
        self.db.commit()
        self.db.refresh(nurse)
        return nurse

    def delete_nurse(self, nurse_id: int):
        nurse = self.db.query(Nurse).filter(Nurse.id == nurse_id).first()
        if nurse:
            self.db.delete(nurse)
            self.db.commit()