import React, { useEffect, useState } from "react";
import axios from "axios";

function Dashboard() {
  const [status, setStatus] = useState("Loading...");

  useEffect(() => {
    axios.get("http://localhost:8000/health")
      .then(res => setStatus(res.data.status))
      .catch(() => setStatus("Error connecting to API"));
  }, []);

  return (
    <div>
      <h2>System Status:</h2>
      <p>{status}</p>
    </div>
  );
}

export default Dashboard;