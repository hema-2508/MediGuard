from app.services.ai_service import ai_predict_interaction
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from itertools import combinations

from app.config.database import SessionLocal
from app.models.drug import Drug
from app.models.interaction import Interaction
from app.models.patient import Patient

router = APIRouter(prefix="/analyze", tags=["Analysis"])


# =====================================================
# REQUEST MODEL
# =====================================================
class AnalyzeRequest(BaseModel):
    patient_id: int
    drugs: list[str]


# =====================================================
# DB SESSION
# =====================================================
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# =====================================================
# HELPERS
# =====================================================
def normalize(text):
    return str(text).strip().lower()


def score_to_label(score):
    if score >= 0.80:
        return "High"
    elif score >= 0.50:
        return "Medium"
    return "Low"


def recommendation(score):
    if score >= 0.80:
        return "Avoid combination immediately"
    elif score >= 0.50:
        return "Use with close monitoring"
    return "No major concern"


# =====================================================
# MAIN ANALYSIS ROUTE
# =====================================================
@router.post("/")
def analyze_prescription(
    data: AnalyzeRequest,
    db: Session = Depends(get_db)
):
    patient = db.query(Patient).filter(
        Patient.id == data.patient_id
    ).first()

    alerts = []
    max_score = 0.0

    drugs = [normalize(d) for d in data.drugs if d.strip()]

    pairs = list(combinations(drugs, 2))

    for drug_a, drug_b in pairs:

        d1 = db.query(Drug).filter(
            Drug.name.ilike(drug_a)
        ).first()

        d2 = db.query(Drug).filter(
            Drug.name.ilike(drug_b)
        ).first()

        interaction = None

        # =================================================
        # KNOWN DATABASE INTERACTION (PRIORITY)
        # =================================================
        if d1 and d2:
            interaction = db.query(Interaction).filter(
                (
                    (Interaction.drug1_id == d1.id) &
                    (Interaction.drug2_id == d2.id)
                ) |
                (
                    (Interaction.drug1_id == d2.id) &
                    (Interaction.drug2_id == d1.id)
                )
            ).first()

        if interaction:
            sev = interaction.severity

            if sev.lower() == "high":
                score = 0.95
            elif sev.lower() == "medium":
                score = 0.65
            else:
                score = 0.25

            max_score = max(max_score, score)

            alerts.append({
                "drug_pair": [drug_a, drug_b],
                "severity": sev,
                "reason": interaction.description,
                "recommendation": recommendation(score),
                "source": "Known Database"
            })

        # =================================================
        # AI MODEL PREDICTION
        # =================================================
        else:
            ai_result = ai_predict_interaction(
                drug_a,
                drug_b
            )

            if ai_result:
                score = float(ai_result["ai_score"])

                max_score = max(max_score, score)

                if score >= 0.50:
                    alerts.append({
                        "drug_pair": [drug_a, drug_b],
                        "severity": score_to_label(score),
                        "reason": f"Predicted by trained GNN model (score {round(score, 3)})",
                        "recommendation": recommendation(score),
                        "source": "AI Model"
                    })

    # =====================================================
    # FINAL RESPONSE
    # =====================================================
    return {
        "patient_id": data.patient_id,
        "patient_age": patient.age if patient else None,
        "input_count": len(drugs),
        "safe": len(alerts) == 0,
        "total_alerts": len(alerts),
        "ai_risk_score": round(max_score, 3),
        "alerts": alerts
    }