import { useEffect, useRef, useState } from "react";
import { api } from "./api.js";
import { Icon } from "./icons.jsx";

// Upload & manage the PDFs that the RAG index is built from.
export default function DocumentPanel({ onChange, toast }) {
  const [docs, setDocs] = useState([]);
  const [busy, setBusy] = useState(false);
  const [drag, setDrag] = useState(false);
  const inputRef = useRef(null);

  async function refresh() {
    try {
      const r = await api.listDocuments();
      setDocs(r.documents || []);
    } catch {
      /* backend offline — leave list empty */
    }
  }

  useEffect(() => {
    refresh();
  }, []);

  async function ingest(file) {
    if (!file) return;
    if (file.type !== "application/pdf" && !file.name.toLowerCase().endsWith(".pdf")) {
      toast?.("Only PDF files are supported", "error");
      return;
    }
    setBusy(true);
    try {
      await api.uploadDocument(file);
      await refresh();
      onChange?.();
      toast?.(`Indexed “${file.name}”`, "ok");
    } catch (e) {
      toast?.("Upload failed — is the backend running?", "error");
    } finally {
      setBusy(false);
      if (inputRef.current) inputRef.current.value = "";
    }
  }

  async function remove(name) {
    if (!confirm(`Remove “${name}” from the index?`)) return;
    setBusy(true);
    try {
      await api.deleteDocument(name);
      await refresh();
      onChange?.();
      toast?.(`Removed “${name}”`, "info");
    } catch {
      toast?.("Could not remove document", "error");
    } finally {
      setBusy(false);
    }
  }

  function onDrop(e) {
    e.preventDefault();
    setDrag(false);
    if (busy) return;
    ingest(e.dataTransfer.files?.[0]);
  }

  return (
    <section className="side-section">
      <div className="side-title">
        <span>Documents</span>
        <button
          type="button"
          className="upload-btn"
          aria-disabled={busy}
          onClick={() => inputRef.current?.click()}
        >
          <Icon name="plus" size={14} />
          {busy ? "Working…" : "Add PDF"}
        </button>
        <input
          ref={inputRef}
          type="file"
          accept="application/pdf"
          hidden
          onChange={(e) => ingest(e.target.files?.[0])}
        />
      </div>

      {docs.length > 0 ? (
        <ul className="docs-list">
          {docs.map((d) => (
            <li key={d.source} className="doc">
              <Icon name="file" size={16} className="doc-ico" />
              <span className="doc-name" title={d.source}>
                {d.source}
              </span>
              {d.chunks != null && <span className="doc-chunks" title={`${d.chunks} chunks`}>{d.chunks}</span>}
              <button
                type="button"
                className="doc-del"
                onClick={() => remove(d.source)}
                aria-label={`Remove ${d.source}`}
                title="Remove"
                disabled={busy}
              >
                <Icon name="trash" size={15} />
              </button>
            </li>
          ))}
        </ul>
      ) : (
        <p className="empty-line">No documents indexed yet.</p>
      )}

      <div
        className={`dropzone${drag ? " drag" : ""}`}
        role="button"
        tabIndex={0}
        onClick={() => inputRef.current?.click()}
        onKeyDown={(e) => (e.key === "Enter" || e.key === " ") && inputRef.current?.click()}
        onDragOver={(e) => {
          e.preventDefault();
          setDrag(true);
        }}
        onDragLeave={() => setDrag(false)}
        onDrop={onDrop}
      >
        <Icon name="upload" size={20} className="dz-ico" />
        <div>
          Drop a PDF or <b>browse</b>
        </div>
      </div>
    </section>
  );
}
