const API_BASE = import.meta.env.DEV ? "http://localhost:8000" : "";

export async function scanRepository(repoUrl) {
  const response = await fetch(`${API_BASE}/api/scan`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ repo_url: repoUrl }),
  });
  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: "Scan failed" }));
    throw new Error(error.detail || "Scan failed");
  }
  return response.json();
}

export async function downloadReport(scanData) {
  try {
    const response = await fetch(`${API_BASE}/api/report/pdf`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(scanData),
    });
    if (!response.ok) throw new Error("Report generation failed");
    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `SecureShip_Report_${scanData.repo_name?.replace("/", "_") || "report"}.pdf`;
    a.click();
    URL.revokeObjectURL(url);
  } catch (e) {
    alert("Failed to generate PDF report: " + e.message);
  }
}
/* Cache buster */
