// In production, API is served from the same origin
// In development, it's on localhost:8000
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
