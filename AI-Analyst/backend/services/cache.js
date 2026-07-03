// services/cache.js — Phase 21: cache repeated answers.
// If the same question was already answered, return the stored answer instead of
// calling Gemini again (saves tokens, cost, and latency).
import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const FILE = path.join(__dirname, "..", "data", "cache.json");
const TTL_MS = 1000 * 60 * 60 * 24; // 24h

let cache = load();
function load() {
  try {
    return JSON.parse(fs.readFileSync(FILE, "utf8"));
  } catch {
    return {};
  }
}
function save() {
  fs.mkdirSync(path.dirname(FILE), { recursive: true });
  fs.writeFileSync(FILE, JSON.stringify(cache, null, 2));
}

// Normalise so "What is the leave policy?" == "what is the leave policy"
function key(namespace, text) {
  return namespace + ":" + text.toLowerCase().replace(/\s+/g, " ").replace(/[?.!]+$/, "").trim();
}

export function get(namespace, text) {
  const hit = cache[key(namespace, text)];
  if (!hit) return null;
  if (Date.now() - hit.at > TTL_MS) return null;
  return hit.value;
}

export function set(namespace, text, value) {
  cache[key(namespace, text)] = { at: Date.now(), value };
  save();
}

export function clear() {
  cache = {};
  save();
}
