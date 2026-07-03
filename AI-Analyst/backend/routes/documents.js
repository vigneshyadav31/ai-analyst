// routes/documents.js  (Phase 12 — upload & manage documents)
import { Router } from "express";
import multer from "multer";
import path from "path";
import fs from "fs";
import { fileURLToPath } from "url";
import { ingestPdf } from "../services/ingest.js";
import { sources, removeSource, count } from "../services/vectorDB.js";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const docsDir = path.join(__dirname, "..", "documents");
fs.mkdirSync(docsDir, { recursive: true });

const storage = multer.diskStorage({
  destination: (_req, _file, cb) => cb(null, docsDir),
  filename: (_req, file, cb) => cb(null, file.originalname),
});
const upload = multer({
  storage,
  fileFilter: (_req, file, cb) =>
    cb(null, file.mimetype === "application/pdf" || file.originalname.toLowerCase().endsWith(".pdf")),
});

const router = Router();

// List indexed documents.
router.get("/documents", (_req, res) => {
  res.json({ totalChunks: count(), documents: sources() });
});

// Upload a PDF and index it immediately.
router.post("/documents", upload.single("file"), async (req, res) => {
  try {
    if (!req.file) return res.status(400).json({ error: "Upload a PDF as form field 'file'." });
    const result = await ingestPdf(req.file.path, req.file.originalname);
    res.json({ ok: true, ...result });
  } catch (err) {
    console.error("upload error:", err.message);
    res.status(500).json({ error: "Failed to ingest PDF", detail: err.message });
  }
});

// Remove a document (its chunks + the file).
router.delete("/documents/:name", (req, res) => {
  const name = req.params.name;
  const removed = removeSource(name);
  const filePath = path.join(docsDir, name);
  if (fs.existsSync(filePath)) fs.unlinkSync(filePath);
  res.json({ ok: true, removedChunks: removed });
});

export default router;
