// services/chunker.js
// Split long text into overlapping chunks.
// Too big -> retrieval pulls in noise + blows the context window.
// Too small -> a single idea gets split and loses meaning. Overlap keeps context across the seam.

/**
 * @param {string} text
 * @param {object} [opts]
 * @param {number} [opts.size=1000]    target characters per chunk
 * @param {number} [opts.overlap=150]  characters shared with the previous chunk
 * @returns {string[]}
 */
export function chunkText(text, { size = 1000, overlap = 150 } = {}) {
  // Normalise whitespace first.
  const clean = text.replace(/\r/g, "").replace(/[ \t]+/g, " ").trim();
  if (!clean) return [];

  // Split into paragraphs, then pack paragraphs into chunks near `size`.
  const paragraphs = clean.split(/\n\s*\n/).map((p) => p.trim()).filter(Boolean);

  const chunks = [];
  let current = "";

  for (const para of paragraphs) {
    if ((current + "\n\n" + para).length > size && current) {
      chunks.push(current.trim());
      // start next chunk with the tail of the previous one (overlap)
      current = current.slice(-overlap) + "\n\n" + para;
    } else {
      current = current ? current + "\n\n" + para : para;
    }
  }
  if (current.trim()) chunks.push(current.trim());

  // Hard-split any chunk still larger than size (e.g. one giant paragraph).
  const final = [];
  for (const c of chunks) {
    if (c.length <= size * 1.5) {
      final.push(c);
    } else {
      for (let i = 0; i < c.length; i += size - overlap) {
        final.push(c.slice(i, i + size));
      }
    }
  }
  return final;
}
