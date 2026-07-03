// scripts/ingest.js
// Run with:  npm run ingest
// Reads every PDF in backend/documents/ and indexes it into the vector DB.
import path from "path";
import { fileURLToPath } from "url";
import { ingestFolder } from "../services/ingest.js";
import { count, sources } from "../services/vectorDB.js";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const docsDir = path.join(__dirname, "..", "documents");

console.log(`Ingesting PDFs from: ${docsDir}\n`);
await ingestFolder(docsDir);
console.log(`\nVector DB now holds ${count()} chunks across:`);
console.table(sources());
