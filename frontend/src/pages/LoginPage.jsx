// src/pages/LoginPage.jsx
import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import "./LoginPage.css";

export default function LoginPage() {
  const navigate = useNavigate();

  const [form, setForm] = useState({
    email: "",
    password: "",
  });

  const [loading, setLoading] = useState(false);

  const handleChange = (e) => {
    setForm({
      ...form,
      [e.target.name]: e.target.value,
    });
  };

  const handleLogin = (e) => {
    e.preventDefault();
    setLoading(true);

    setTimeout(() => {
      navigate("/dashboard");
    }, 1000);
  };

  return (
    <div className="login-page">
      <div className="overlay"></div>

      <div className="login-card">
        <div className="logo-section">
          <h1>🛡️ MediGuard AI</h1>
          <p>Doctor Access Portal</p>
        </div>

        <form onSubmit={handleLogin}>
          <label>Email</label>
          <input
            type="email"
            name="email"
            placeholder="doctor@hospital.com"
            value={form.email}
            onChange={handleChange}
            required
          />

          <label>Password</label>
          <input
            type="password"
            name="password"
            placeholder="Enter password"
            value={form.password}
            onChange={handleChange}
            required
          />

          <button type="submit">
            {loading ? "Signing In..." : "Sign In"}
          </button>

          <div className="forgot">
            <a href="/">Forgot Password?</a>
          </div>
        </form>

        <div className="footer-note">
          HIPAA-ready secure login • JWT ready
        </div>
      </div>
    </div>
  );
}