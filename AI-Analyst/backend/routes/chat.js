// routes/chat.js
import { Router } from "express";
import { chat } from "../services/gemini.js";
import { answerQuestion } from "../services/rag.js";
import { inputGuard, sanitizeOutput } from "../middleware/guardrails.js";
import * as cache from "../services/cache.js";
import { logRequest, estimateCost } from "../services/logger.js";
import { getHistory, addTurn } from "../services/memory.js";

const router = Router();

// Plain chat with Gemini (Stage 1 — no documents).
router.post("/chat", inputGuard, async (req, res) => {
  try {
    const { message, history = [] } = req.body;
    const messages = [...history, { role: "user", text: message }];
    const { text, usage } = await chat({
      system: "You are a helpful, concise assistant.",
      messages,
      temperature: 0.7,
    });
    const { text: safe } = sanitizeOutput(text);
    res.json({ reply: safe, usage });
  } catch (err) {
    console.error("chat error:", err?.response?.data || err.message);
    res.status(500).json({ error: "Gemini call failed", detail: err?.response?.data || err.message });
  }
});

// Grounded RAG answer (Stage 2) with cache + guardrails + logging + memory.
router.post("/ask", inputGuard, async (req, res) => {
  const started = Date.now();
  try {
    const { question, sessionId } = req.body;
    const history = sessionId ? getHistory(sessionId) : req.body.history || [];

    // Phase 21 — cache (only for fresh questions, not follow-ups that depend on history).
    const cacheable = history.length === 0;
    const cached = cacheable ? cache.get("ask", question) : null;
    if (cached) {
      logRequest({ route: "ask", question, cached: true, grounded: cached.grounded, latencyMs: Date.now() - started, tokens: 0, costUSD: 0 });
      return res.json({ ...cached, cached: true });
    }

    const result = await answerQuestion(question, { history });
    const { text: safeAnswer, redactions } = sanitizeOutput(result.answer);
    const payload = {
      answer: safeAnswer,
      citations: result.citations,
      grounded: result.grounded,
      redactions,
    };

    if (cacheable && result.grounded) cache.set("ask", question, payload);
    if (sessionId) {
      addTurn(sessionId, "user", question);
      addTurn(sessionId, "model", safeAnswer);
    }

    logRequest({
      route: "ask",
      question,
      grounded: result.grounded,
      cached: false,
      latencyMs: Date.now() - started,
      tokens: result.usage?.totalTokenCount || 0,
      costUSD: estimateCost(result.usage),
      citations: result.citations,
    });

    res.json(payload);
  } catch (err) {
    console.error("ask error:", err?.response?.data || err.message);
    res.status(500).json({ error: "RAG answer failed", detail: err?.response?.data || err.message });
  }
});

export default router;
