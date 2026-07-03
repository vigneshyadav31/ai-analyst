# Capstone - Handbook Q&A Assistant

**What it is:** a grounded Q&A assistant over a company handbook. Ask about leave, remote work,
expenses, reviews - it answers ONLY from the document and cites the chunk, remembers your name,
and does arithmetic with a real tool. Every model call is logged for observability.

**Concept stack used:** RAG (chunk -> embed -> retrieve -> grounded answer) | tool use (calculator)
| memory (durable facts) | observability (JSONL call log) | refusal on out-of-scope.

**Run it:**  `python activities/act25_capstone.py`  (scripted demo)
            `python activities/act25_capstone.py --chat`  (interactive)
