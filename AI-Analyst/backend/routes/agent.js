// routes/agent.js — Phase 15 endpoint: the agent that can act through tools.
import { Router } from "express";
import { runAgent } from "../services/agent.js";
import { inputGuard, sanitizeOutput } from "../middleware/guardrails.js";
import { logRequest, estimateCost } from "../services/logger.js";
import { getHistory, addTurn } from "../services/memory.js";
import { getTool } from "../tools/index.js";

const router = Router();

// List available tools (so the frontend / docs can show what the agent can do).
router.get("/tools", (_req, res) => {
  // Lazy import to avoid a cycle at module load.
  import("../tools/index.js").then(({ functionDeclarations }) => {
    res.json({
      tools: functionDeclarations.map((d) => ({
        name: d.name,
        description: d.description,
        requiresApproval: !!getTool(d.name)?.requiresApproval,
      })),
    });
  });
});

// Run the agent. Body: { message, sessionId?, approvals? }
// `approvals` is an object like { send_email: true } to pre-approve risky tools
// (human-in-the-loop): without approval, risky tools are declined.
router.post("/agent", inputGuard, async (req, res) => {
  const started = Date.now();
  try {
    const { message, sessionId, approvals = {} } = req.body;
    const history = sessionId ? getHistory(sessionId) : req.body.history || [];

    const approve = async (call) => approvals[call.name] === true;

    const result = await runAgent(message, { history, approve });
    const { text: safe } = sanitizeOutput(result.answer);

    if (sessionId) {
      addTurn(sessionId, "user", message);
      addTurn(sessionId, "model", safe);
    }

    logRequest({
      route: "agent",
      question: message,
      cached: false,
      tools: result.steps.map((s) => s.tool),
      latencyMs: Date.now() - started,
      tokens: result.usage?.totalTokenCount || 0,
      costUSD: estimateCost({ promptTokenCount: result.usage?.totalTokenCount }),
    });

    res.json({ answer: safe, steps: result.steps, stoppedAtLimit: result.stoppedAtLimit });
  } catch (err) {
    console.error("agent error:", err?.response?.data || err.message);
    res.status(500).json({ error: "Agent failed", detail: err?.response?.data || err.message });
  }
});

export default router;
