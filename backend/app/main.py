from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config.database import Base, engine

from app.routers import health
from app.routers import patients
from app.routers import drugs
from app.routers import interactions
from app.routers import prescription
from app.routers import analyze

import app.models.patient
import app.models.drug
import app.models.interaction
import app.models.prescription

Base.metadata.create_all(bind=engine)

app = FastAPI(title="MediGuard API")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
app.include_router(health.router)
app.include_router(patients.router)
app.include_router(drugs.router)
app.include_router(interactions.router)
app.include_router(prescription.router)
app.include_router(analyze.router)