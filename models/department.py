from sqlalchemy import Column, Integer, String
from models.base import Base

class Department(Base):
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True)
    bed_capacity = Column(Integer)
    staff_count = Column(Integer)
    head = Column(String)