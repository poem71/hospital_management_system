from sqlalchemy import Column, Integer, String, Integer, Enum
from models.base import Base

class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String)
    last_name = Column(String)
    national_id = Column(String, unique=True)
    age = Column(Integer)
    gender = Column(Enum("مرد", "زن", name="gender_enum"))
    phone = Column(String)
    address = Column(String)
    department = Column(String)
    treating_doctor = Column(String)