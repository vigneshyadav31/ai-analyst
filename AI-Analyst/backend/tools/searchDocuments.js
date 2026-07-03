// tools/searchDocuments.js — let the agent search the company documents (RAG retrieval)
// as a tool, so it can decide when grounding is needed.
import { embed } from "../services/embedding.js";
import { search } from "../services/vectorDB.js";

export const schema = {
  name: "search_documents",
  description:
    "Search the company's internal documents (handbook, rules, products) for relevant passages. Use this to answer policy/product/HR questions.",
  parameters: {
    type: "object",
    properties: {
      query: { type: "string", description: "What to look for" },
    },
    required: ["query"],
  },
};

export async function run({ query }) {
  const vec = await embed(query);
  const hits = search(vec, 4).filter((h) => h.score >= 0.4);
  if (hits.length === 0) return { passages: [], note: "Nothing relevant found in documents." };
  return {
    passages: hits.map((h) => ({
      source: h.meta?.source,
      page: h.meta?.page,
      text: h.text,
    })),
  };
}
