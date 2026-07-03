// services/pdfReader.js
// Read a PDF -> text, per page (so we can cite real page numbers later).
// Uses unpdf (a maintained build of Mozilla's pdf.js) — robust on modern PDFs.
import fs from "fs";
import { extractText, getDocumentProxy } from "unpdf";

/**
 * Extract text from a PDF, broken into pages.
 * @param {string} filePath
 * @returns {Promise<{pages: string[], numPages: number, text: string}>}
 */
export async function readPdfPages(filePath) {
  const buffer = new Uint8Array(fs.readFileSync(filePath));
  const pdf = await getDocumentProxy(buffer);
  const { totalPages, text } = await extractText(pdf, { mergePages: false });
  const pages = Array.isArray(text) ? text : [text];
  return { pages, numPages: totalPages, text: pages.join("\n\n") };
}
