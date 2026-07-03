// services/ingest.js
// Ingest pipeline: PDF -> pages -> chunks -> embeddings -> vector DB.
// Reused by both the CLI script and the upload route.
import fs from "fs";
import path from "path";
import { readPdfPages } from "./pdfReader.js";
import { chunkText } from "./chunker.js";
import { embedMany } from "./embedding.js";
import { addRecords, removeSource } from "./vectorDB.js";

/**
 * Ingest one PDF file into the vector DB.
 * @param {string} filePath  absolute path to the PDF
 * @param {string} [sourceName] label used in citations (defaults to file name)
 * @returns {Promise<{source, pages, chunks}>}
 */
export async function ingestPdf(filePath, sourceName) {
  const source = sourceName || path.basename(filePath);

  // Re-ingesting the same file? Drop its old chunks first.
  removeSource(source);

  const { pages } = await readPdfPages(filePath);

  const records = [];
  for (let p = 0; p < pages.length; p++) {
    const chunks = chunkText(pages[p]);
    if (chunks.length === 0) continue;

    const embeddings = await embedMany(chunks);
    chunks.forEach((text, i) => {
      records.push({
        text,
        embedding: embeddings[i],
        meta: { source, page: p + 1, chunkIndex: i },
      });
    });
    process.stdout.write(`  ${source}: page ${p + 1}/${pages.length} (${chunks.length} chunks)\r`);
  }

  addRecords(records);
  console.log(`\n✓ ${source}: ${pages.length} pages -> ${records.length} chunks indexed`);
  return { source, pages: pages.length, chunks: records.length };
}

/** Ingest every PDF in a folder. */
export async function ingestFolder(dir) {
  const files = fs.readdirSync(dir).filter((f) => f.toLowerCase().endsWith(".pdf"));
  if (files.length === 0) {
    console.log(`No PDFs found in ${dir}. Drop some PDFs there and re-run.`);
    return [];
  }
  const results = [];
  for (const f of files) {
    results.push(await ingestPdf(path.join(dir, f), f));
  }
  return results;
}
