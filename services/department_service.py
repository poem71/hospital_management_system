# services/department_service.py
from typing import Dict, Any

from sqlalchemy.orm import Session
from models.department import Department

class DepartmentService:
    def __init__(self, db: Session):
        self.db = db

    def create_department(self,  data: Dict[str, Any]):
        department = Department(**data)
        self.db.add(department)
        self.db.commit()
        self.db.refresh(department)
        return department

    def get_all_departments(self):
        return self.db.query(Department).all()

    def update_department(self, dept_id: int,  data: Dict[str, Any]):
        dept = self.db.query(Department).filter(Department.id == dept_id).first()
        if not dept:
            raise ValueError("بخش یافت نشد!")
        for key, value in data.items():
            if hasattr(dept, key):
                setattr(dept, key, value)
        self.db.commit()
        self.db.refresh(dept)
        return dept

    def delete_department(self, dept_id: int):
        dept = self.db.query(Department).filter(Department.id == dept_id).first()
        if dept:
            self.db.delete(dept)
            self.db.commit()