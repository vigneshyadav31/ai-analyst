"""
Activity 19 - Chat with your PDF (RAG, the real way)
The 'easy way' is uploading a file to a chat. The ENGINEER way is the pipeline below: load the
document, chunk it, embed the chunks, retrieve the top chunks for a question, and answer from them -
printing which chunk it used.
Boss mode: ask something the document does NOT cover and watch it say 'Not in the documents'.

Loads .md/.txt directly, or any .pdf if 'pypdf' is installed. Retrieval runs with real Gemini
embeddings (or a TF-IDF fallback without a key); the answer step uses the LLM when a key is present.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from lib import llm
from lib.rag import RAG

ROOT = os.path.dirname(os.path.dirname(__file__))
DOC = os.path.join(ROOT, "data", "handbook.md")


def load(path):
    if path.lower().endswith(".pdf"):
        from pypdf import PdfReader  # pip install pypdf to point this at a real PDF
        return "\n".join(p.extract_text() or "" for p in PdfReader(path).pages)
    with open(path, encoding="utf-8") as f:
        return f.read()


text = load(DOC)
rag = RAG().add(text, source=os.path.basename(DOC)).build()
print(f"Loaded '{os.path.basename(DOC)}' -> {len(rag.chunks)} chunks | embedding mode: {rag.mode}\n")

QUESTIONS = [
    "How many days of annual leave do I get and how far in advance must I request it?",
    "Can I work fully remote, and what's the home-office allowance?",
    "What is the company's parental leave policy?",   # BOSS: not in the document -> must refuse
]

print("=" * 70); print("SHIP THIS - ask-my-document with source chunks"); print("=" * 70)
for q in QUESTIONS:
    res = rag.answer(q, k=3)
    print(f"\nQ: {q}")
    print(f"A: {res['answer']}")
    used = ", ".join(f"chunk {c.idx}" for c, _ in res["hits"])
    print(f"   retrieved: {used}  | top score {res['hits'][0][1]:.2f}  | grounded={res['grounded']}")

print("\nNote: the parental-leave question isn't in the handbook - a good RAG bot refuses instead "
      "of inventing. (With no key, the answer step is extractive; retrieval still works.)")
