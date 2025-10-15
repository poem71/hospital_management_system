from sqlalchemy import Column, Integer, String
from models.base import Base

class Doctor(Base):
    __tablename__ = "doctors"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    specialty = Column(String)
    medical_license = Column(String, unique=True)
    phone = Column(String)
    department = Column(String)