// services/logger.js — Phase 19/20: tracing + token/cost/latency logging + monitoring.
// Every answer is appended as one JSON line to logs/requests.jsonl, and we expose
// aggregate stats so you can watch quality/cost/latency over time.
import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const FILE = path.join(__dirname, "..", "logs", "requests.jsonl");

// Approximate Gemini pricing (USD per 1M tokens). Adjust to current rates.
const PRICE = {
  inputPerM: 0.3, // gemini-2.5-flash input
  outputPerM: 2.5, // gemini-2.5-flash output
};

export function estimateCost(usage = {}) {
  const inTok = usage.promptTokenCount || 0;
  const outTok = usage.candidatesTokenCount || 0;
  const cost = (inTok / 1e6) * PRICE.inputPerM + (outTok / 1e6) * PRICE.outputPerM;
  return Number(cost.toFixed(6));
}

/** Append one structured log line. */
export function logRequest(entry) {
  const line = JSON.stringify({ time: new Date().toISOString(), ...entry });
  fs.mkdirSync(path.dirname(FILE), { recursive: true });
  fs.appendFileSync(FILE, line + "\n");
}

/** Read all log lines back (for the stats endpoint). */
export function readLogs() {
  try {
    return fs
      .readFileSync(FILE, "utf8")
      .trim()
      .split("\n")
      .filter(Boolean)
      .map((l) => JSON.parse(l));
  } catch {
    return [];
  }
}

/** Aggregate stats for monitoring (Phase 20). */
export function stats() {
  const logs = readLogs();
  const n = logs.length;
  if (n === 0) return { requests: 0 };
  const sum = (f) => logs.reduce((a, x) => a + (f(x) || 0), 0);
  return {
    requests: n,
    avgLatencyMs: Math.round(sum((x) => x.latencyMs) / n),
    totalTokens: sum((x) => x.tokens),
    totalCostUSD: Number(sum((x) => x.costUSD).toFixed(4)),
    cacheHits: logs.filter((x) => x.cached).length,
    groundedRate: Number((logs.filter((x) => x.grounded).length / n).toFixed(2)),
    byRoute: logs.reduce((m, x) => ((m[x.route] = (m[x.route] || 0) + 1), m), {}),
  };
}
