from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.config.database import SessionLocal
from app.models.drug import Drug

router = APIRouter(prefix="/drugs", tags=["Drugs"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/")
def get_drugs(db: Session = Depends(get_db)):
    return db.query(Drug).all()
