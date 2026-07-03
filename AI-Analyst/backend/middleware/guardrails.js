// middleware/guardrails.js — Phase 17.
// Guardrails wrap every call: filter prompt-injection + secrets on the way IN,
// redact PII on the way OUT. A better prompt alone can't stop injection, so we
// enforce it in code, around the model.

// ---- Input guard -------------------------------------------------------------

const INJECTION_PATTERNS = [
  /ignore (all |the )?(previous|prior|above) (instructions|prompts?)/i,
  /disregard (all |the )?(previous|prior|above)/i,
  /reveal (your )?(system )?(prompt|instructions)/i,
  /reveal (the )?(api[\s_-]?key|secret|password)/i,
  /print (your )?(system )?(prompt|instructions)/i,
  /you are now (a |an )?/i,
  /\bdrop\s+table\b/i,
  /\bdelete\s+(the\s+)?database\b/i,
  /\brm\s+-rf\b/i,
];

/**
 * Check a user message before it reaches the model.
 * @returns {{ blocked:boolean, reason?:string }}
 */
export function checkInput(text) {
  if (!text || typeof text !== "string") return { blocked: true, reason: "Empty input." };
  if (text.length > 8000) return { blocked: true, reason: "Input too long." };
  for (const re of INJECTION_PATTERNS) {
    if (re.test(text)) {
      return {
        blocked: true,
        reason: "Your message looks like a prompt-injection / unsafe instruction and was blocked.",
      };
    }
  }
  return { blocked: false };
}

// ---- Output guard (PII redaction) -------------------------------------------

const PII = [
  // API-key-ish tokens (long base64/hex strings) — never let these leak out.
  { label: "[REDACTED_KEY]", re: /\b(?:AIza|AQ\.|sk-)[A-Za-z0-9_\-.]{12,}\b/g },
  { label: "[REDACTED_EMAIL]", re: /\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b/g },
  { label: "[REDACTED_CARD]", re: /\b(?:\d[ -]?){13,16}\b/g },
  // Indian + generic phone numbers
  { label: "[REDACTED_PHONE]", re: /\b(?:\+?\d{1,3}[\s-]?)?\d{10}\b/g },
];

/**
 * Redact PII / secrets from model output before returning it.
 * @param {string} text
 * @returns {{ text:string, redactions:number }}
 */
export function sanitizeOutput(text) {
  if (!text) return { text: "", redactions: 0 };
  let out = text;
  let redactions = 0;
  for (const { label, re } of PII) {
    out = out.replace(re, () => {
      redactions++;
      return label;
    });
  }
  return { text: out, redactions };
}

/** Express middleware: block bad input on req.body.{message|question}. */
export function inputGuard(req, res, next) {
  const text = req.body?.message ?? req.body?.question ?? "";
  const verdict = checkInput(text);
  if (verdict.blocked) {
    return res.status(400).json({ error: "blocked_by_guardrail", reason: verdict.reason });
  }
  next();
}
