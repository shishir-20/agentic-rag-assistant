const BASE_URL = "http://127.0.0.1:8000";

// ── Chat ──────────────────────────────────────────────────────────────────────

export async function sendMessage(question) {
  const response = await fetch(`${BASE_URL}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });
  if (!response.ok) throw new Error(`Server error: ${response.status}`);
  return response.json();
}

// ── Upload PDF/DOCX ───────────────────────────────────────────────────────────

export async function uploadDocument(file) {
  const formData = new FormData();
  formData.append("file", file);
  const response = await fetch(`${BASE_URL}/upload`, {
    method: "POST",
    body: formData,
  });
  if (!response.ok) {
    const err = await response.json();
    throw new Error(err.detail || `Upload failed: ${response.status}`);
  }
  return response.json();
}

// ── Documents list ────────────────────────────────────────────────────────────

export async function getDocuments() {
  const response = await fetch(`${BASE_URL}/documents`);
  if (!response.ok) throw new Error("Failed to fetch documents");
  return response.json();
}

export async function clearDocuments() {
  const response = await fetch(`${BASE_URL}/documents`, { method: "DELETE" });
  if (!response.ok) throw new Error("Failed to clear documents");
  return response.json();
}

// ── Health ────────────────────────────────────────────────────────────────────

export async function checkHealth() {
  try {
    const response = await fetch(`${BASE_URL}/health`, { signal: AbortSignal.timeout(3000) });
    return response.ok;
  } catch {
    return false;
  }
}