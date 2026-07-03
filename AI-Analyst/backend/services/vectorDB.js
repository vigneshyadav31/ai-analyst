// services/vectorDB.js
// A tiny local vector database: stores {id, text, embedding, meta} in one JSON file
// and searches by cosine similarity. No server, no Python — perfect for this scale.
import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const STORE_PATH = path.join(__dirname, "..", "data", "store.json");

let store = load();

function load() {
  try {
    return JSON.parse(fs.readFileSync(STORE_PATH, "utf8"));
  } catch {
    return { records: [] };
  }
}

function save() {
  fs.mkdirSync(path.dirname(STORE_PATH), { recursive: true });
  fs.writeFileSync(STORE_PATH, JSON.stringify(store, null, 2));
}

/** Cosine similarity — the angle between two vectors. 1 = same direction = same meaning. */
export function cosine(a, b) {
  let dot = 0,
    na = 0,
    nb = 0;
  for (let i = 0; i < a.length; i++) {
    dot += a[i] * b[i];
    na += a[i] * a[i];
    nb += b[i] * b[i];
  }
  if (na === 0 || nb === 0) return 0;
  return dot / (Math.sqrt(na) * Math.sqrt(nb));
}

/** Add many records at once. Each: { text, embedding, meta:{source, page, chunkIndex} } */
export function addRecords(records) {
  let id = store.records.length;
  for (const r of records) {
    store.records.push({ id: id++, ...r });
  }
  save();
}

/** Wipe everything (used before a fresh re-ingest). */
export function clear() {
  store = { records: [] };
  save();
}

export function count() {
  return store.records.length;
}

/** List which documents are currently indexed and how many chunks each has. */
export function sources() {
  const map = {};
  for (const r of store.records) {
    const s = r.meta?.source ?? "unknown";
    map[s] = (map[s] || 0) + 1;
  }
  return Object.entries(map).map(([source, chunks]) => ({ source, chunks }));
}

/** Remove every chunk that came from one source file. */
export function removeSource(source) {
  const before = store.records.length;
  store.records = store.records.filter((r) => r.meta?.source !== source);
  save();
  return before - store.records.length;
}

/**
 * Return the top-k most similar chunks to a query embedding.
 * @returns {Array<{score, text, meta}>}
 */
export function search(queryEmbedding, k = 5) {
  return store.records
    .map((r) => ({ score: cosine(queryEmbedding, r.embedding), text: r.text, meta: r.meta }))
    .sort((a, b) => b.score - a.score)
    .slice(0, k);
}
