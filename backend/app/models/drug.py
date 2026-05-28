from sqlalchemy import Column, Integer, String
from app.config.database import Base

class Drug(Base):
    __tablename__ = "drugs"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    category = Column(String)