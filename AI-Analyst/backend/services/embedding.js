// services/embedding.js
// Thin wrapper around Gemini embeddings so the rest of the app never touches the API directly.
// Input:  "Leave Policy"  ->  Output: [0.22, 0.77, 0.54, ...] (a 768-dim vector)
export { embed, embedMany } from "./gemini.js";
