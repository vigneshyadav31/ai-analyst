// services/memory.js — conversation memory (Phase 16).
// Keeps the recent turns per session so the analyst remembers context across messages.
// Persisted to data/memory.json so it survives restarts.
import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const FILE = path.join(__dirname, "..", "data", "memory.json");
const MAX_TURNS = 12; // keep the last N turns (6 exchanges) to bound the context window

let sessions = load();

function load() {
  try {
    return JSON.parse(fs.readFileSync(FILE, "utf8"));
  } catch {
    return {};
  }
}
function save() {
  fs.mkdirSync(path.dirname(FILE), { recursive: true });
  fs.writeFileSync(FILE, JSON.stringify(sessions, null, 2));
}

/** Get the recent history for a session as [{role, text}]. */
export function getHistory(sessionId) {
  return sessions[sessionId]?.turns ?? [];
}

/** Append a turn and trim to the window. */
export function addTurn(sessionId, role, text) {
  if (!sessions[sessionId]) sessions[sessionId] = { turns: [] };
  sessions[sessionId].turns.push({ role, text });
  if (sessions[sessionId].turns.length > MAX_TURNS) {
    sessions[sessionId].turns = sessions[sessionId].turns.slice(-MAX_TURNS);
  }
  save();
}

/** Forget a session. */
export function clearSession(sessionId) {
  delete sessions[sessionId];
  save();
}
