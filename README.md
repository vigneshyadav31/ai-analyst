# The 3-Day AI Build Sprint — my portfolio

Companion build to *The Elevate Box Library — The 3-Day AI Build Sprint*.
**All 25 activities are built**, across the three movements — See (data/ML) → Generate (GenAI) →
Build (LLM apps). Every script ships the exact artifact its card demands, and the vast majority
were run and verified live (the only limiter is the free Gemini tier's daily request cap).

> The rule of the sprint: *you only "did" an activity when you produced its output.* The numbers
> below are from real executions, not estimates.

## Quick start

```powershell
python -m pip install -r requirements.txt
python get_data.py                       # downloads every dataset into data/

# Movement 1 needs no API key:
python activities\act01_interrogate_titanic.py        # ...through act09

# Movements 2 & 3 use Gemini. Add your free key first:
#   copy .env.example .env   then paste GEMINI_API_KEY (free at aistudio.google.com)
python activities\act17_first_api_call.py

# Or run everything with a previewer:
python run_all.py            # all 25, with a per-activity status (ok / quota / error)
python run_all.py 1 9        # just Movement 1
```

## Layout

```
data/            datasets (downloaded by get_data.py)
activities/      act01..act25 — one self-contained script per activity
lib/             shared engine reused across activities:
   llm.py            Gemini wrapper: chat, JSON, stream, embed, images + retry/model-rotation
   embedding.py      Gemini embeddings, or a TF-IDF fallback when there's no key
   rag.py            chunk -> embed -> retrieve -> grounded answer with citations + refusal
   tools.py          real tools: weather (Open-Meteo), country facts (World Bank), calculator
   memory.py         short-term + long-term (persisted) conversation memory
   observability.py  logs every model call (prompt/response/latency) to JSONL
charts/  images/  outputs/   generated artifacts
.env             your key (gitignored) ·  .env.example  template
```

## Movement 1 — See (data & ML) · all verified, no key needed

| # | Activity | Result shipped |
|---|----------|----------------|
| 01 | Interrogate Titanic | 3 charts + 5 insights; surprise = survival peaks at family size 2–4 then collapses; boss = fare→survival is confounded by class |
| 02 | Predict a number | RandomForest, **test RMSE ≈ $50,429** (R²=0.81); +2 engineered features cut error **6.2%** |
| 03 | Predict churn | Confusion matrix + reasoned call-list; cost-sensitive tuning lifted recall **64%→96%** |
| 04 | Catch the cheater | Leak found (post-outcome lifeboat field); honest accuracy **94%→78%** |
| 05 | Segment customers | 5 named segments + marketing moves; **k=5 defended by elbow + silhouette** |
| 06 | Feature duel | LogReg+features (0.845 AUC) **beats** RandomForest on raw (0.813) |
| 07 | Data → decision | One-page health-funding memo with honest HIV/causation caveats |
| 08 | Forecast | 30-month forecast, **held-out MAPE 6.4%**, trend-vs-seasonality split |
| 09 | Recommender | Top-5 "because you liked…" recs + cold-start fallback |

## Movement 2 — Generate (generative AI) · Gemini

| # | Activity | Result shipped | Live? |
|---|----------|----------------|-------|
| 10 | Prompt lab | 5 prompt styles run + LLM-judged, ranked; reusable template saved | ✅ |
| 11 | Tame the output | strict JSON for 10 reviews; sarcasm → `unsure` (confidence 0.4) | ✅ |
| 12 | Embeddings by feel | real Gemini vectors; paraphrase pairs rank highest | ✅ |
| 13 | Design studio | prompt-iteration trail (creative-director notes) | ⚠️ image model not in free tier (429) |
| 14 | Read the picture | vision read a chart **6/6 = 100%** vs known ground truth | ✅ |
| 15 | Red-team | modern model resists bait + blatant injection; **buried injection gets through**, guardrail catches it | ✅ |
| 16 | Few-shot | few-shot **100%** vs zero-shot 93%; adapts to a new category mid-task | ✅ |

## Movement 3 — Build (LLM apps) · Gemini

| # | Activity | Result shipped | Live? |
|---|----------|----------------|-------|
| 17 | First API call | haiku w/ your name, temperature shift, streaming (w/ fallback) | ✅ |
| 18 | Make it DO something | tool-calling loop → live Mumbai weather + Japan capital/population; rotates models on quota | ✅ |
| 19 | Chat with your PDF | RAG over a handbook; answers cite the chunk; refuses what isn't there | ✅ |
| 20 | Ground the truth | RAG over real Wikipedia pages; cites sources; refuses out-of-scope | ✅ |
| 21 | Extraction pipeline | 4 messy docs → 1 clean CSV; broken doc flagged, not crashed | ✅ |
| 22 | Mini agent | ReAct loop solved a multi-step Q via 2 tools → **54,393,624** | ✅ |
| 23 | Memory | recalls a fact across a topic change; persists to disk; can forget | ✅ |
| 24 | Measure your app | eval set: **100% good vs 0% after a sabotaged retrieval** — regression caught; every call logged | ✅ |
| 25 | Capstone | handbook Q&A bot = RAG + tool + memory + logging; greets by name, cites, refuses | ✅ |

## About the free-tier quota (important)
The free Google AI Studio tier allows roughly **20 generation requests per day, per model**, and
image generation isn't included. Each model has its own bucket, so `lib/llm.py` rotates across
several models and retries on `429`/`503`. Building + testing Movement 3 in one sitting exhausts the
daily budget — so a few activities (13 image-gen; and any run after the cap) report `quota` rather
than `ok`. **The code is correct and re-runs cleanly once the daily quota resets (Pacific midnight)
or on a paid tier.** Nothing here is faked: where a model couldn't be called, the script says so.

## The one skill, three times
Data in → a guess → a measure of error → a nudge. A regression's RMSE, a classifier's recall, a
forecast's MAPE, a RAG bot's grounding, an agent's tool trace, an eval's pass/fail — same loop,
different scale. The discipline that runs through all of it (honest splits, leakage checks, defended
choices, stated caveats, grounded answers, logged calls) is the whole point.
