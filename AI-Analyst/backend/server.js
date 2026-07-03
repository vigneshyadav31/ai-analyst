// server.js — AI Analyst backend entry point.
import express from "express";
import cors from "cors";
import "dotenv/config";
import chatRoutes from "./routes/chat.js";
import documentRoutes from "./routes/documents.js";
import agentRoutes from "./routes/agent.js";
import statsRoutes from "./routes/stats.js";
import { count } from "./services/vectorDB.js";

const app = express();
const PORT = process.env.PORT || 5000;

app.use(cors());
app.use(express.json({ limit: "2mb" }));

// --- Simple in-memory rate limiter (Phase 19/Stage 4) -----------------------
const WINDOW_MS = 60_000;
const MAX_REQ = 60; // per IP per minute
const hits = new Map();
app.use("/api", (req, res, next) => {
  const ip = req.ip;
  const now = Date.now();
  const rec = hits.get(ip) || { count: 0, start: now };
  if (now - rec.start > WINDOW_MS) {
    rec.count = 0;
    rec.start = now;
  }
  rec.count++;
  hits.set(ip, rec);
  if (rec.count > MAX_REQ) {
    return res.status(429).json({ error: "rate_limited", retryAfterMs: WINDOW_MS - (now - rec.start) });
  }
  next();
});

app.use((req, _res, next) => {
  console.log(`${req.method} ${req.url}`);
  next();
});

app.get("/api/health", (_req, res) => {
  res.json({ status: "ok", indexedChunks: count(), model: process.env.GEMINI_MODEL });
});

app.use("/api", chatRoutes);
app.use("/api", documentRoutes);
app.use("/api", agentRoutes);
app.use("/api", statsRoutes);

app.listen(PORT, () => {
  console.log(`\n🚀 Server Running on http://localhost:${PORT}`);
  console.log(`   Health: http://localhost:${PORT}/api/health  ·  Stats: /api/stats`);
  console.log(`   Indexed chunks: ${count()}`);
  if (count() === 0) console.log(`   (No documents indexed yet — run "npm run ingest")`);
});
