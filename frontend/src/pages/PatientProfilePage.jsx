// src/pages/PatientProfilePage.jsx
import React from "react";
import "./PatientProfilePage.css";

export default function PatientProfilePage() {
  const patient = {
    id: "P-10024",
    name: "John Carter",
    age: 65,
    gender: "Male",

    conditions: [
      "Type 2 Diabetes",
      "Hypertension",
      "Atrial Fibrillation",
    ],

    allergies: [
      "Penicillin",
      "Sulfa Drugs",
    ],

    medications: [
      "Metformin 500mg",
      "Warfarin 5mg",
      "Atorvastatin 20mg",
    ],

    labs: {
      creatinine: "1.8 mg/dL",
      egfr: "52 mL/min",
      ast: "44 U/L",
      alt: "39 U/L",
      inr: "2.8",
    },

    genetics: {
      cyp2c9: "Reduced Metabolism",
      cyp2c19: "Normal",
      cyp3a4: "Normal",
    },
  };

  return (
    <div className="patient-page">
      {/* Header */}
      <div className="patient-header">
        <div>
          <h1>👤 Patient Profile</h1>
          <p>Clinical Context for Personalized Risk Analysis</p>
        </div>
      </div>

      {/* Top Summary */}
      <div className="summary-grid">
        <div className="summary-card">
          <p>Patient ID</p>
          <h2>{patient.id}</h2>
        </div>

        <div className="summary-card">
          <p>Name</p>
          <h2>{patient.name}</h2>
        </div>

        <div className="summary-card">
          <p>Age</p>
          <h2>{patient.age}</h2>
        </div>

        <div className="summary-card">
          <p>Gender</p>
          <h2>{patient.gender}</h2>
        </div>
      </div>

      {/* Main Grid */}
      <div className="profile-grid">
        {/* Conditions */}
        <div className="profile-card">
          <h3>🩺 Conditions</h3>
          <ul>
            {patient.conditions.map((item, i) => (
              <li key={i}>{item}</li>
            ))}
          </ul>
        </div>

        {/* Allergies */}
        <div className="profile-card">
          <h3>⚠ Allergies</h3>
          <ul>
            {patient.allergies.map((item, i) => (
              <li key={i}>{item}</li>
            ))}
          </ul>
        </div>

        {/* Medications */}
        <div className="profile-card">
          <h3>💊 Current Medications</h3>
          <ul>
            {patient.medications.map((item, i) => (
              <li key={i}>{item}</li>
            ))}
          </ul>
        </div>

        {/* Labs */}
        <div className="profile-card">
          <h3>🧪 Lab Values</h3>

          <div className="lab-row">
            <span>Creatinine</span>
            <b>{patient.labs.creatinine}</b>
          </div>

          <div className="lab-row">
            <span>eGFR</span>
            <b>{patient.labs.egfr}</b>
          </div>

          <div className="lab-row">
            <span>AST</span>
            <b>{patient.labs.ast}</b>
          </div>

          <div className="lab-row">
            <span>ALT</span>
            <b>{patient.labs.alt}</b>
          </div>

          <div className="lab-row">
            <span>INR</span>
            <b>{patient.labs.inr}</b>
          </div>
        </div>

        {/* Genetics */}
        <div className="profile-card full-width">
          <h3>🧬 Genetics (CYP450)</h3>

          <div className="gene-grid">
            <div className="gene-box">
              <p>CYP2C9</p>
              <h4>{patient.genetics.cyp2c9}</h4>
            </div>

            <div className="gene-box">
              <p>CYP2C19</p>
              <h4>{patient.genetics.cyp2c19}</h4>
            </div>

            <div className="gene-box">
              <p>CYP3A4</p>
              <h4>{patient.genetics.cyp3a4}</h4>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}