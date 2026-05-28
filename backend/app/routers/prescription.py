from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.config.database import SessionLocal
from app.models.prescription import Prescription

router = APIRouter(prefix="/prescription", tags=["Prescription"])

class PrescriptionRequest(BaseModel):
    patient_id: int
    drug_list: list[str]

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/")
def create_prescription(data: PrescriptionRequest, db: Session = Depends(get_db)):
    new_entry = Prescription(
        patient_id=data.patient_id,
        drug_list=",".join(data.drug_list)
    )
    db.add(new_entry)
    db.commit()
    return {"message": "Prescription saved"}