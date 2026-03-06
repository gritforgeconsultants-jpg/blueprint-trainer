const BASE = "http://localhost:8000";

export async function fetchBlueprints() {
  const res = await fetch(`${BASE}/api/blueprints/`);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

export async function scanInbox() {
  const res = await fetch(`${BASE}/api/import/scan`, { method: "POST" });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

export function pdfUrl(filename) {
  return `${BASE}/pdfs/${filename}`;
}
