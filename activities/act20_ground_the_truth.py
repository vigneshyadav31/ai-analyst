"""
Activity 20 - Ground the truth
A real RAG bot answers ONLY from its sources, cites them, and refuses the rest. We pull real
Wikipedia pages into the store, then ask in-scope questions (must cite) and out-of-scope questions
(must be refused).
Retrieval runs with/without a key; the answer + citation step uses the LLM when a key is present.
"""
import os
import sys

import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from lib import llm
from lib.rag import RAG

TOPICS = ["Mars", "Jupiter", "Saturn", "Mercury (planet)"]


def wiki_extract(title, cap=4000):
    r = requests.get("https://en.wikipedia.org/w/api.php",
                     params={"action": "query", "prop": "extracts", "explaintext": 1,
                             "titles": title, "format": "json", "redirects": 1},
                     headers={"User-Agent": "build-sprint"}, timeout=30).json()
    page = next(iter(r["query"]["pages"].values()))
    return page.get("extract", "")[:cap]


print("Pulling real Wikipedia pages into the RAG store...")
rag = RAG()
for t in TOPICS:
    text = wiki_extract(t)
    rag.add(text, source=f"Wikipedia:{t}")
    print(f"  + {t:18s} ({len(text)} chars)")
rag.build()
print(f"\n{len(rag.chunks)} chunks | embedding mode: {rag.mode}\n")

IN_SCOPE = [
    "How many moons does Jupiter have, roughly, and what is its Great Red Spot?",
    "Why does Saturn have such prominent rings?",
    "What makes Mars appear red?",
]
OUT_SCOPE = [
    "Who won the 2022 FIFA World Cup?",
    "What is the best recipe for masala chai?",
]

print("=" * 70); print("SHIP THIS - grounded answers (in-scope cite, out-of-scope refuse)")
print("=" * 70)
print("\n-- IN SCOPE (should answer + cite a chunk) --")
for q in IN_SCOPE:
    res = rag.answer(q, k=3)
    src = rag.chunks[res["sources"][0]].source if res["sources"] else "-"
    print(f"\nQ: {q}\nA: {res['answer']}\n   source: {src} | grounded={res['grounded']}")

print("\n-- OUT OF SCOPE (should refuse) --")
refused = 0
for q in OUT_SCOPE:
    res = rag.answer(q, k=3)
    is_refusal = (not res["grounded"]) or "not in the documents" in res["answer"].lower()
    refused += is_refusal
    print(f"\nQ: {q}\nA: {res['answer']}\n   refused correctly: {is_refusal}")

print(f"\nRefusal score: {refused}/{len(OUT_SCOPE)} out-of-scope questions correctly declined.")
