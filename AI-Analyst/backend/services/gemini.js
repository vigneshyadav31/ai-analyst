// services/gemini.js
// One place for every Gemini call: chat (system/user, temperature, tokens, JSON) + embeddings.
// Uses the free Gemini REST API via axios — no SDK needed.
import axios from "axios";
import "dotenv/config";

const API_KEY = process.env.GEMINI_API_KEY;
const MODEL = process.env.GEMINI_MODEL || "gemini-2.5-flash-lite";
const EMBED_MODEL = process.env.GEMINI_EMBED_MODEL || "gemini-embedding-001";
const BASE = "https://generativelanguage.googleapis.com/v1beta/models";

if (!API_KEY) {
  console.warn("⚠️  GEMINI_API_KEY is missing. Copy .env.example -> .env and add your key.");
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

/**
 * POST to Gemini with retry + exponential backoff on 429 (rate limit) and 503.
 * Free tier allows ~5 requests/minute, so transient 429s are expected — we respect
 * the server's suggested retry delay when given, otherwise back off exponentially.
 */
async function postWithRetry(url, body, { retries = 5 } = {}) {
  let attempt = 0;
  while (true) {
    try {
      return await axios.post(url, body, {
        headers: { "Content-Type": "application/json" },
        timeout: 60000,
      });
    } catch (err) {
      const status = err?.response?.status;
      const retriable = status === 429 || status === 503 || status === 500;
      if (!retriable || attempt >= retries) throw err;

      // Honour the server's RetryInfo if present, else exponential backoff.
      const details = err?.response?.data?.error?.details || [];
      const retryInfo = details.find((d) => (d["@type"] || "").includes("RetryInfo"));
      const suggested = retryInfo?.retryDelay
        ? parseFloat(retryInfo.retryDelay) * 1000
        : 0;
      const wait = Math.max(suggested, 1000 * 2 ** attempt) + Math.floor(Math.random() * 500);
      attempt++;
      console.warn(`  Gemini ${status} — retry ${attempt}/${retries} in ${Math.round(wait)}ms`);
      await sleep(wait);
    }
  }
}

/**
 * Call Gemini once.
 * @param {object} opts
 * @param {string} [opts.system]      System instruction (steers behaviour)
 * @param {string} [opts.prompt]      Single user message (shortcut)
 * @param {Array}  [opts.messages]    [{ role: "user"|"model", text }] for multi-turn
 * @param {number} [opts.temperature] 0 = deterministic, higher = more creative
 * @param {number} [opts.maxTokens]   Output token budget
 * @param {boolean}[opts.json]        Force structured JSON output
 * @returns {Promise<{text:string, usage:object}>}
 */
export async function chat({
  system,
  prompt,
  messages,
  temperature = 0.2,
  maxTokens = 1024,
  json = false,
} = {}) {
  if (!messages) {
    messages = [{ role: "user", text: prompt ?? "" }];
  }

  const contents = messages.map((m) => ({
    role: m.role === "model" || m.role === "assistant" ? "model" : "user",
    parts: [{ text: m.text }],
  }));

  const body = {
    contents,
    generationConfig: {
      temperature,
      maxOutputTokens: maxTokens,
      // gemini-2.5-flash "thinks" by default and can spend the whole output budget on
      // hidden reasoning, returning empty text. Disable it for fast, direct answers.
      thinkingConfig: { thinkingBudget: 0 },
      ...(json ? { responseMimeType: "application/json" } : {}),
    },
  };
  if (system) body.systemInstruction = { parts: [{ text: system }] };

  const url = `${BASE}/${MODEL}:generateContent?key=${API_KEY}`;
  const { data } = await postWithRetry(url, body);

  const text =
    data?.candidates?.[0]?.content?.parts?.map((p) => p.text).join("") ?? "";
  const usage = data?.usageMetadata ?? {};
  return { text, usage };
}

/**
 * Lower-level call that supports function/tool calling and raw multi-part contents.
 * Used by the agent loop. Returns the model's reply parts so the caller can detect
 * functionCall parts and feed back functionResponse parts.
 * @param {object} opts
 * @param {string} [opts.system]
 * @param {Array}  opts.contents       raw Gemini contents array (roles: user|model|function)
 * @param {Array}  [opts.tools]        function declarations from the tool registry
 * @param {number} [opts.temperature]
 * @param {number} [opts.maxTokens]
 * @returns {Promise<{parts:Array, functionCalls:Array, text:string, usage:object}>}
 */
export async function generate({
  system,
  contents,
  tools,
  temperature = 0.2,
  maxTokens = 1024,
} = {}) {
  const body = {
    contents,
    generationConfig: {
      temperature,
      maxOutputTokens: maxTokens,
      thinkingConfig: { thinkingBudget: 0 },
    },
  };
  if (system) body.systemInstruction = { parts: [{ text: system }] };
  if (tools?.length) body.tools = [{ functionDeclarations: tools }];

  const url = `${BASE}/${MODEL}:generateContent?key=${API_KEY}`;
  const { data } = await postWithRetry(url, body);

  const parts = data?.candidates?.[0]?.content?.parts ?? [];
  const functionCalls = parts.filter((p) => p.functionCall).map((p) => p.functionCall);
  const text = parts
    .filter((p) => p.text)
    .map((p) => p.text)
    .join("");
  return { parts, functionCalls, text, usage: data?.usageMetadata ?? {} };
}

/** Parse a JSON answer safely even if the model wraps it in ```json fences. */
export async function chatJSON(opts) {
  const { text, usage } = await chat({ ...opts, json: true });
  const cleaned = text.replace(/^```(?:json)?/i, "").replace(/```$/, "").trim();
  try {
    return { data: JSON.parse(cleaned), usage };
  } catch {
    return { data: null, raw: text, usage };
  }
}

/**
 * Embed a single piece of text into a vector.
 * @param {string} text
 * @returns {Promise<number[]>}
 */
export async function embed(text) {
  const url = `${BASE}/${EMBED_MODEL}:embedContent?key=${API_KEY}`;
  const body = {
    model: `models/${EMBED_MODEL}`,
    content: { parts: [{ text }] },
  };
  const { data } = await postWithRetry(url, body);
  return data?.embedding?.values ?? [];
}

/** Embed many texts (sequentially — keeps us inside the free rate limit). */
export async function embedMany(texts) {
  const out = [];
  for (const t of texts) {
    out.push(await embed(t));
  }
  return out;
}

export const config = { MODEL, EMBED_MODEL };
