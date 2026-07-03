# 🔎 AI Analyst

An AI that answers questions over **your own company documents** — grounded in real
sources with citations, not hallucinated. Built from first principles following the
*ElevateBox · The AI Analyst* roadmap.

```
User → React frontend → Express backend → Gemini API
                              │
                         Vector DB (local) ← your PDFs (embedded)
                              │
                     Grounded answer + citations
```

## What's built (all 4 stages / Phases 1–22)

| Stage | Capability | Where |
|-------|-----------|-------|
| 1 · Talk to the model | Gemini calls: system/user prompts, temperature, token budget, JSON, embeddings, **retry + backoff on rate limits** | `services/gemini.js` |
| 2 · Give it your docs | Read PDFs → chunk → embed → store → retrieve top-k → **answer with citations**; refuses when nothing relevant | `services/{pdfReader,chunker,embedding,vectorDB,rag}.js` |
| 3 · Let it act | Tools (search docs, weather, employee DB, email, ticket) via **function calling**; **agent loop** (plan→act→observe) with a stop condition; **human-in-the-loop** for risky tools; **conversation memory** | `tools/*`, `services/agent.js`, `services/memory.js` |
| 4 · Make it production | **Guardrails** (prompt-injection block + PII redaction), **golden-set eval** with LLM-as-judge + regression gate, **tracing** (token/cost/latency logs), **monitoring** stats, **caching**, **rate limiting** | `middleware/guardrails.js`, `evaluation/*`, `services/{logger,cache}.js`, `server.js` |
| UI | React chat with 3 modes (RAG / Agent / plain), document upload, citations, tool-step trace, live stats | `frontend/` |

The analyst **refuses to answer** when nothing relevant is found — that's the grounding guarantee.

### The three modes
- **Ask documents (RAG)** — grounded answers with citations, cached.
- **Agent (uses tools)** — plans, calls tools (weather, employee DB, file a ticket…), and remembers the conversation.
- **Plain chat** — Gemini with no documents.

## Prerequisites

- Node.js 18+ (tested on v24)
- A free Gemini API key → https://aistudio.google.com → *Get API key*

## Setup

### 1. Backend

```bash
cd backend
npm install
cp .env.example .env        # then paste your GEMINI_API_KEY into .env
```

Add documents and index them:

```bash
node scripts/make-samples.js   # optional: creates sample company PDFs
npm run ingest                 # reads every PDF in backend/documents/ into the vector DB
npm run dev                    # starts the API on http://localhost:5000
```

### 2. Frontend (new terminal)

```bash
cd frontend
npm install
npm run dev                    # opens http://localhost:5173
```

Open http://localhost:5173 and ask a question.

### Run the evaluation (Phase 18)

```bash
cd backend
npm run eval        # scores answers vs the golden set with an LLM judge; gates at 80%
```

> On the free Gemini tier (~5 requests/min) the eval is slow because it makes ~2 calls
> per question — the built-in retry/backoff handles the 429s automatically.

## How it works

1. **Ingest** (`npm run ingest`): each PDF is read page-by-page, split into overlapping
   ~1000-char chunks, each chunk is embedded with `gemini-embedding-001` (3072-dim vector),
   and stored in `backend/data/store.json`.
2. **Ask**: your question is embedded, compared to every chunk by **cosine similarity**,
   and the top-5 chunks become the grounded context for Gemini.
3. **Answer**: Gemini answers using *only* that context, with inline `[source, page N]`
   citations. If nothing scores above the relevance threshold, it refuses.

## API

| Method | Route | Purpose |
|--------|-------|---------|
| GET  | `/api/health` | status + indexed chunk count |
| POST | `/api/ask` | grounded RAG answer `{question, sessionId?, history?}` (cached + logged) |
| POST | `/api/agent` | agent that uses tools `{message, sessionId?, approvals?}` |
| POST | `/api/chat` | plain Gemini chat `{message, history?}` |
| GET  | `/api/tools` | list available agent tools |
| GET  | `/api/documents` | list indexed documents |
| POST | `/api/documents` | upload a PDF (form field `file`) and index it |
| DELETE | `/api/documents/:name` | remove a document |
| GET  | `/api/stats` | monitoring: requests, avg latency, tokens, cost, cache hits |
| GET  | `/api/logs?limit=20` | recent request traces |

All `/api/*` routes are rate-limited (60 req/min/IP) and pass input through the
prompt-injection guardrail; answers are PII-redacted before they leave the server.

## Deployment (Phase 22)

- **Backend → Render**: `backend/render.yaml` is a ready blueprint. Set `GEMINI_API_KEY` in the dashboard.
- **Frontend → Vercel**: `frontend/vercel.json` builds the Vite app and proxies `/api/*`
  to your backend — edit the `destination` URL to your Render URL.

## Project structure

```
AI-Analyst/
├── backend/
│   ├── services/   gemini, pdfReader, chunker, embedding, vectorDB, rag,
│   │               ingest, agent, memory, logger, cache
│   ├── tools/      searchDocuments, weather, database, email, ticket, index
│   ├── routes/     chat, documents, agent, stats
│   ├── middleware/ guardrails (prompt-injection + PII)
│   ├── evaluation/ goldenset.json, run.js, results.json
│   ├── scripts/    ingest, make-samples
│   ├── documents/  your PDFs        data/  store.json + cache + memory
│   ├── logs/       requests.jsonl, tickets.json, emails.json
│   ├── render.yaml
│   └── server.js
└── frontend/       React + Vite (3 modes, citations, tool trace, live stats)
```

## First-principles answers (the "explain it" bar)

- **Token / context window** — text is split into tokens; the window caps how many fit in one call, so we chunk + retrieve instead of stuffing whole PDFs.
- **Temperature 0** — deterministic output; we use ~0.1 for grounded answers so they stick to the sources.
- **Embeddings + cosine** — text becomes a direction in 3072-d space; similar meaning → small angle → high cosine, which is how retrieval finds relevant chunks.
- **Why RAG cuts hallucination (and what it doesn't fix)** — it grounds answers in retrieved text, but can't fix bad retrieval or wrong source documents.
- **Model vs agent** — a model calls one tool when asked; an agent loops (plan→act→observe) and decides which tools to call and when to stop.
- **Why function calling needs a schema** — the model only emits a structured request `{name, args}`; *your code* runs the function. The schema tells it the valid shape.
- **Prompt injection** — malicious instructions inside input/documents; a better prompt can't fully stop it, so we filter in code around the model (guardrails) and validate output.
- **Measuring non-deterministic output** — you can't diff strings; use a golden set + an LLM judge and track accuracy/regressions over time.
- **Fine-tune vs RAG** — RAG when the knowledge changes or must be cited; fine-tune for style/format, not for facts that move.
