from sqlalchemy import Column, Integer, String, Enum
from models.base import Base

class Nurse(Base):
    __tablename__ = "nurses"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    department = Column(String)
    shift = Column(Enum("صبح", "عصر", "شب", name="shift_enum"))
    phone = Column(String)