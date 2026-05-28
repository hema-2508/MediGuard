import React from "react";
import { useNavigate } from "react-router-dom";
import "./DashboardPage.css";

import {
  LineChart,
  Line,
  PieChart,
  Pie,
  Cell,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
} from "recharts";

export default function DashboardPage() {
  const navigate = useNavigate();

  const stats = [
    { title: "Total Prescriptions Today", value: 248, color: "#1677ff" },
    { title: "High Risk Alerts", value: 19, color: "#ff4d4f" },
    { title: "AI Predictions Triggered", value: 54, color: "#722ed1" },
    { title: "Safe Prescriptions", value: 229, color: "#52c41a" },
    { title: "Avg Risk Score", value: "62%", color: "#fa8c16" },
  ];

  const alertsTrend = [
    { day: "Mon", alerts: 8 },
    { day: "Tue", alerts: 12 },
    { day: "Wed", alerts: 10 },
    { day: "Thu", alerts: 17 },
    { day: "Fri", alerts: 14 },
    { day: "Sat", alerts: 9 },
    { day: "Sun", alerts: 6 },
  ];

  const riskDistribution = [
    { name: "Low", value: 58, color: "#52c41a" },
    { name: "Medium", value: 27, color: "#fa8c16" },
    { name: "High", value: 15, color: "#ff4d4f" },
  ];

  const riskyDrugs = [
    { drug: "Warfarin", score: 95 },
    { drug: "Aspirin", score: 84 },
    { drug: "Ibuprofen", score: 73 },
    { drug: "Metformin", score: 51 },
    { drug: "Atorvastatin", score: 43 },
  ];

  return (
    <div className="dashboard-page">
      <div className="topbar">
        <div>
          <h1>🛡️ MediGuard Dashboard</h1>
          <p>Hospital Medication Safety Intelligence Center</p>
        </div>

        <button
          className="quick-btn"
          onClick={() => navigate("/analyze")}
        >
          + Analyze Prescription
        </button>
      </div>

      <div className="stats-grid">
        {stats.map((item, i) => (
          <div key={i} className="stat-card">
            <p>{item.title}</p>
            <h2 style={{ color: item.color }}>{item.value}</h2>
          </div>
        ))}
      </div>

      <div className="charts-grid">
        <div className="chart-card">
          <h3>Alerts Trend</h3>
          <ResponsiveContainer width="100%" height={260}>
            <LineChart data={alertsTrend}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="day" />
              <YAxis />
              <Tooltip />
              <Line
                type="monotone"
                dataKey="alerts"
                stroke="#1677ff"
                strokeWidth={3}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>

        <div className="chart-card">
          <h3>Risk Distribution</h3>
          <ResponsiveContainer width="100%" height={260}>
            <PieChart>
              <Pie
                data={riskDistribution}
                cx="50%"
                cy="50%"
                outerRadius={90}
                dataKey="value"
                label
              >
                {riskDistribution.map((entry, index) => (
                  <Cell key={index} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>

        <div className="chart-card full-width">
          <h3>Top Risky Drugs</h3>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={riskyDrugs}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="drug" />
              <YAxis />
              <Tooltip />
              <Bar
                dataKey="score"
                fill="#ff4d4f"
                radius={[6, 6, 0, 0]}
              />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}