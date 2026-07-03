// src/api.js — all backend calls in one place.
const j = (r) => r.json();

export const api = {
  health: () => fetch("/api/health").then(j),

  // Plain Gemini chat (Stage 1).
  chat: (message, history = []) =>
    fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, history }),
    }).then(j),

  // Grounded RAG answer over documents (Stage 2).
  ask: (question, history = []) =>
    fetch("/api/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question, history }),
    }).then(j),

  // Agent that can act through tools (Stage 3).
  agent: (message, sessionId, approvals = {}) =>
    fetch("/api/agent", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, sessionId, approvals }),
    }).then(j),

  tools: () => fetch("/api/tools").then(j),
  stats: () => fetch("/api/stats").then(j),
  logs: (limit = 20) => fetch(`/api/logs?limit=${limit}`).then(j),

  listDocuments: () => fetch("/api/documents").then(j),

  uploadDocument: (file) => {
    const form = new FormData();
    form.append("file", file);
    return fetch("/api/documents", { method: "POST", body: form }).then(j);
  },

  deleteDocument: (name) =>
    fetch(`/api/documents/${encodeURIComponent(name)}`, { method: "DELETE" }).then(j),
};
