from sqlalchemy import Column, Integer, String
from app.config.database import Base

class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    drug1_id = Column(Integer)
    drug2_id = Column(Integer)
    severity = Column(String)
    description = Column(String)