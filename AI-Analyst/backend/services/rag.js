// services/rag.js
// The RAG pipeline (Stage 2): question -> embed -> search vector DB -> top-k chunks ->
// grounded Gemini prompt -> answer WITH citations. Refuses when nothing relevant is found.
import { embed } from "./embedding.js";
import { search } from "./vectorDB.js";
import { chat } from "./gemini.js";

const MIN_SCORE = 0.4; // below this, retrieved chunks aren't really relevant

const SYSTEM = `You are "AI Analyst", a careful assistant that answers ONLY from the provided company documents.
Rules:
- Use ONLY the information in the CONTEXT. Do not use outside knowledge.
- If the context does not contain the answer, say: "I couldn't find that in the documents."
- Cite your sources inline like [source, page N] using the labels given in the context.
- Be concise and factual.`;

/**
 * Answer a question grounded in the indexed documents.
 * @param {string} question
 * @param {object} [opts]
 * @param {number} [opts.k=5]
 * @param {Array}  [opts.history]  prior turns [{role, text}] for follow-ups
 * @returns {Promise<{answer, citations, chunks, grounded, usage}>}
 */
export async function answerQuestion(question, { k = 5, history = [] } = {}) {
  const qVec = await embed(question);
  const hits = search(qVec, k).filter((h) => h.score >= MIN_SCORE);

  if (hits.length === 0) {
    return {
      answer: "I couldn't find that in the documents.",
      citations: [],
      chunks: [],
      grounded: false,
      usage: {},
    };
  }

  const context = hits
    .map((h, i) => {
      const label = `${h.meta?.source ?? "doc"}, page ${h.meta?.page ?? "?"}`;
      return `[#${i + 1} | ${label}]\n${h.text}`;
    })
    .join("\n\n---\n\n");

  const userPrompt = `CONTEXT:\n${context}\n\nQUESTION: ${question}\n\nAnswer using only the context above, with inline citations.`;

  const messages = [...history, { role: "user", text: userPrompt }];

  const { text, usage } = await chat({
    system: SYSTEM,
    messages,
    temperature: 0.1,
    maxTokens: 1024,
  });

  const citations = hits.map((h) => ({
    source: h.meta?.source ?? "doc",
    page: h.meta?.page ?? null,
    score: Number(h.score.toFixed(3)),
  }));

  return { answer: text.trim(), citations, chunks: hits, grounded: true, usage };
}
