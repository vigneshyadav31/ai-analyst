"""
Activity 24 - Measure your app (evals + observability)
'It works on the demo' isn't enough. We add an eval set (questions with expected answers), score
each automatically, log EVERY model call (prompt, response, latency), and - boss mode - make a
deliberately bad change and prove the evals catch the regression.
System under test: the handbook RAG bot from Activity 19.
Needs a Gemini key.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from lib import llm
from lib.observability import CallLog
from lib.rag import RAG

ROOT = os.path.dirname(os.path.dirname(__file__))
OUT = os.path.join(ROOT, "outputs")

# eval set: question + the keywords a correct answer must contain
EVAL = [
    ("How many days of annual leave per year?", ["18"]),
    ("How many sick days per year?", ["10"]),
    ("What is the home-office setup allowance?", ["15,000", "15000"]),
    ("How many days a week can I work remotely?", ["3"]),
    ("When do performance reviews happen?", ["June", "December"]),
]


def build_bot(chunk_size):
    text = open(os.path.join(ROOT, "data", "handbook.md"), encoding="utf-8").read()
    return RAG().add(text, "handbook.md", size=chunk_size).build()


def score(answer, expected):
    return any(str(k).lower() in answer.lower() for k in expected)


def run_eval(bot, log, label, sabotage=False):
    hits = 0
    print(f"\n--- {label} ---")
    for q, expected in EVAL:
        hit = bot.retrieve(q, k=2)
        # a realistic regression: retrieval is broken, so the model gets NO real context
        ctx = "(no relevant context found)" if sabotage else "\n".join(c.text for c, _ in hit)
        ans = log.chat(f"Answer ONLY from this context in one short sentence.\n\nContext:\n{ctx}\n\nQ: {q}",
                       tag=f"{label}:{q[:20]}", temperature=0)
        ok = score(ans, expected)
        hits += ok
        print(f"  [{'PASS' if ok else 'FAIL'}] {q}  -> {ans.strip()[:70]}")
    acc = hits / len(EVAL)
    print(f"  score: {hits}/{len(EVAL)} = {acc:.0%}")
    return acc


if not llm.have_key():
    print("[no key] Add a Gemini key in .env. Eval set has", len(EVAL), "questions.")
    sys.exit(0)

log = CallLog(os.path.join(OUT, "act24_calls.log.jsonl"))
print("=" * 70); print("EVAL REPORT"); print("=" * 70)

good = run_eval(build_bot(chunk_size=600), log, "GOOD config (sensible chunks)")

# ---- BOSS MODE: a deliberately bad change - retrieval returns nothing useful ----
bad = run_eval(build_bot(chunk_size=600), log, "BAD config (retrieval broken, no context)", sabotage=True)

print("\n" + "=" * 70)
print(f"SHIP THIS: eval score {good:.0%} (good) vs {bad:.0%} (after a bad change).")
print(f"The evals {'CAUGHT' if bad < good else 'did NOT catch'} the regression "
      f"({good:.0%} -> {bad:.0%}).")
print(f"Observability: {log.summary()}")
print(f"Call log -> outputs/act24_calls.log.jsonl")
