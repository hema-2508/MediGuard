// src/pages/AnalysisPage.jsx

import React, { useState } from "react";
import axios from "axios";
import "./AnalysisPage.css";

export default function AnalysisPage() {
  const [patientId, setPatientId] = useState("1");
  const [drugs, setDrugs] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  const analyzePrescription = async () => {
    try {
      setLoading(true);
      setResult(null);

      const drugList = drugs
        .split(",")
        .map((item) => item.trim())
        .filter((item) => item !== "");

      const res = await axios.post("http://localhost:8000/analyze/", {
        patient_id: parseInt(patientId),
        drugs: drugList,
      });

      setResult(res.data);
    } catch (error) {
      console.error(error);
      alert("Backend connection error");
    } finally {
      setLoading(false);
    }
  };

  const getRiskScore = () => {
    if (!result) return 0;

    if (result.ai_risk_score !== undefined) {
      return Math.round(result.ai_risk_score * 100);
    }

    if (result.total_alerts === 0) return 12;

    const hasHigh = result.alerts.some(
      (item) =>
        item.severity?.toLowerCase() === "high" ||
        item.severity?.toLowerCase() === "major"
    );

    if (hasHigh) return 91;

    const hasMedium = result.alerts.some(
      (item) =>
        item.severity?.toLowerCase() === "medium" ||
        item.severity?.toLowerCase() === "moderate"
    );

    if (hasMedium) return 58;

    return 25;
  };

  const riskScore = getRiskScore();

  const getRiskLevel = () => {
    if (riskScore >= 80) return "HIGH";
    if (riskScore >= 50) return "MODERATE";
    return "LOW";
  };

  const getRiskColor = () => {
    if (riskScore >= 80) return "#ff4d4f";
    if (riskScore >= 50) return "#fa8c16";
    return "#52c41a";
  };

  const severityColor = (severity) => {
    const value = severity?.toLowerCase();

    if (value === "high" || value === "major") return "#ff4d4f";
    if (value === "medium" || value === "moderate") return "#fa8c16";
    return "#52c41a";
  };

  return (
    <div className="analysis-page">
      {/* Header */}
      <div className="analysis-header">
        <div>
          <h1>💊 MediGuard AI Analyzer</h1>
          <p>
            Real-Time Drug Interaction Detection • Risk Scoring • Clinical Support
          </p>
        </div>
      </div>

      {/* Input Card */}
      <div className="input-card">
        <div className="input-grid">
          <input
            type="number"
            placeholder="Patient ID"
            value={patientId}
            onChange={(e) => setPatientId(e.target.value)}
          />

          <input
            type="text"
            placeholder="Enter drugs (example: warfarin, aspirin)"
            value={drugs}
            onChange={(e) => setDrugs(e.target.value)}
          />
        </div>

        <button onClick={analyzePrescription} disabled={loading}>
          {loading ? "Analyzing..." : "Analyze Prescription"}
        </button>
      </div>

      {/* Loading */}
      {loading && (
        <div className="loader-card">
          <div className="spinner"></div>
          <p>Running AI safety analysis...</p>
        </div>
      )}

      {/* Results */}
      {result && !loading && (
        <>
          {/* KPI Cards */}
          <div className="summary-grid">
            <div className="summary-card">
              <p>Patient Age</p>
              <h2>{result.patient_age || "N/A"}</h2>
            </div>

            <div className="summary-card">
              <p>Total Alerts</p>
              <h2>{result.total_alerts}</h2>
            </div>

            <div className="summary-card">
              <p>Prescription Status</p>
              <h2 style={{ color: result.safe ? "#52c41a" : "#ff4d4f" }}>
                {result.safe ? "SAFE" : "UNSAFE"}
              </h2>
            </div>

            <div className="summary-card">
              <p>Drugs Entered</p>
              <h2>{result.input_count || drugs.split(",").length}</h2>
            </div>
          </div>

          {/* Risk Meter */}
          <div className="risk-card">
            <div
              className="risk-circle"
              style={{
                borderColor: getRiskColor(),
                boxShadow: `0 0 25px ${getRiskColor()}40`,
              }}
            >
              <span>{riskScore}%</span>
            </div>

            <div className="risk-info">
              <h2 style={{ color: getRiskColor() }}>
                {getRiskLevel()} RISK
              </h2>

              <p>
                {riskScore >= 80 &&
                  "Critical medication interaction detected. Immediate review required."}

                {riskScore >= 50 &&
                  riskScore < 80 &&
                  "Moderate risk identified. Clinical monitoring advised."}

                {riskScore < 50 &&
                  "Low interaction probability. Appears clinically acceptable."}
              </p>
            </div>
          </div>

          {/* Alerts */}
          <div className="alerts-section">
            <h2>Clinical Alerts</h2>

            {result.alerts?.length === 0 && (
              <div className="safe-box">
                ✅ No dangerous drug interactions detected.
              </div>
            )}

            {result.alerts?.map((alert, index) => (
              <div key={index} className="alert-card">
                <div className="alert-row">
                  <h3>{alert.drug_pair?.join(" + ")}</h3>

                  <span
                    className="badge"
                    style={{
                      background: severityColor(alert.severity),
                    }}
                  >
                    {alert.severity}
                  </span>
                </div>

                <p>{alert.reason}</p>

                <p>
                  <strong>{alert.recommendation}</strong>
                </p>

                <p className="source">
                  Source: {alert.source || "MediGuard AI Engine"}
                </p>
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  );
}