from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.config.database import SessionLocal
from app.models.interaction import Interaction

router = APIRouter(prefix="/interactions", tags=["Interactions"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/")
def get_interactions(db: Session = Depends(get_db)):
    return db.query(Interaction).all()