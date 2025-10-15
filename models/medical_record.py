from sqlalchemy import Column, Integer, String, Date, Text, Enum
from models.base import Base

class MedicalRecord(Base):
    __tablename__ = "medical_records"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer)
    admission_date = Column(Date)
    diagnosis = Column(Text)
    prescribed_medications = Column(Text)
    discharge_status = Column(Enum("بستری", "ترخیص شده", name="discharge_enum"))