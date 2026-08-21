import { supabase } from "./supabaseClient";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

export async function listDocuments() {
  // If Supabase client is initialized in frontend, fetch directly for faster/realtime queries
  if (supabase) {
    const { data, error } = await supabase
      .from("documents")
      .select("*")
      .order("created_at", { ascending: false });
    if (!error && data) {
      return data;
    }
  }

  // Fallback to FastAPI endpoint
  const res = await fetch(`${API_URL}/documents`);
  if (!res.ok) throw new Error("Failed to list documents");
  return res.json();
}

export async function uploadDocument(file) {
  const formData = new FormData();
  formData.append("file", file);
  const res = await fetch(`${API_URL}/documents`, { method: "POST", body: formData });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || "Upload failed");
  }
  return res.json();
}

export async function deleteDocument(id) {
  if (supabase) {
    const { error } = await supabase.from("documents").delete().eq("id", id);
    if (!error) {
      return { deleted: id };
    }
  }

  // Fallback to FastAPI endpoint
  const res = await fetch(`${API_URL}/documents/${id}`, { method: "DELETE" });
  if (!res.ok) throw new Error("Delete failed");
  return res.json();
}

export async function askQuestion(question) {
  const res = await fetch(`${API_URL}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });
  if (!res.ok) throw new Error("Chat request failed");
  return res.json();
}
