from sqlalchemy import Column, Integer, String
from app.config.database import Base

class Prescription(Base):
    __tablename__ = "prescriptions"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer)
    drug_list = Column(String)