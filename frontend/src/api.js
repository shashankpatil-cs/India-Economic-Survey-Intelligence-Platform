const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

function authHeaders(token) {
  const headers = {};
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }
  return headers;
}

// --- Admin Survey Management ---

export async function listAdminSurveys(token) {
  const res = await fetch(`${API_URL}/admin/surveys`, {
    headers: authHeaders(token),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || "Failed to list surveys");
  }
  return res.json();
}

export async function uploadAdminSurvey(file, year, title, volume, token) {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("year", year);
  if (title) formData.append("title", title);
  if (volume) formData.append("volume", volume);

  const res = await fetch(`${API_URL}/admin/surveys/upload`, {
    method: "POST",
    headers: authHeaders(token),
    body: formData,
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || "Upload and indexing failed");
  }
  return res.json();
}

export async function deleteAdminSurvey(surveyId, token) {
  const res = await fetch(`${API_URL}/admin/surveys/${surveyId}`, {
    method: "DELETE",
    headers: authHeaders(token),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || "Delete survey failed");
  }
  return res.json();
}

// --- Chat & Claude Agent ---

export async function sendChatMessage(question, sessionId, years, token) {
  const headers = {
    "Content-Type": "application/json",
    ...authHeaders(token),
  };

  const payload = {
    question,
    session_id: sessionId || null,
    years: years && years.length > 0 ? years : null,
    top_k: 3,
  };

  const res = await fetch(`${API_URL}/chat`, {
    method: "POST",
    headers,
    body: JSON.stringify(payload),
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || "Chat request failed");
  }
  return res.json();
}

export async function listChatSessions(token) {
  const res = await fetch(`${API_URL}/chat/sessions`, {
    headers: authHeaders(token),
  });
  if (!res.ok) return [];
  return res.json();
}

export async function getSessionMessages(sessionId, token) {
  const res = await fetch(`${API_URL}/chat/sessions/${sessionId}/messages`, {
    headers: authHeaders(token),
  });
  if (!res.ok) return [];
  return res.json();
}

export async function deleteChatSession(sessionId, token) {
  const res = await fetch(`${API_URL}/chat/sessions/${sessionId}`, {
    method: "DELETE",
    headers: authHeaders(token),
  });
  return res.json();
}

// --- Saved Reports ---

export async function saveReport(reportData, token) {
  const res = await fetch(`${API_URL}/reports`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      ...authHeaders(token),
    },
    body: JSON.stringify(reportData),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || "Failed to save report");
  }
  return res.json();
}

export async function listSavedReports(token) {
  const res = await fetch(`${API_URL}/reports`, {
    headers: authHeaders(token),
  });
  if (!res.ok) return [];
  return res.json();
}

export async function deleteSavedReport(reportId, token) {
  const res = await fetch(`${API_URL}/reports/${reportId}`, {
    method: "DELETE",
    headers: authHeaders(token),
  });
  if (!res.ok) throw new Error("Failed to delete report");
  return res.json();
}

// --- Indicators Quick Lookup ---

export async function getIndicatorData(name, year) {
  const url = year ? `${API_URL}/indicators/${name}?year=${year}` : `${API_URL}/indicators/${name}`;
  const res = await fetch(url);
  if (!res.ok) throw new Error("Failed to fetch indicator");
  return res.json();
}
