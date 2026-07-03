// routes/stats.js — Phase 20 monitoring endpoint.
import { Router } from "express";
import { stats, readLogs } from "../services/logger.js";

const router = Router();

router.get("/stats", (_req, res) => res.json(stats()));

// Recent raw log lines (newest first) for a simple trace view.
router.get("/logs", (req, res) => {
  const limit = Number(req.query.limit || 20);
  res.json(readLogs().slice(-limit).reverse());
});

export default router;
