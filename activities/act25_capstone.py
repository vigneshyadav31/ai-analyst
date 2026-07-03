"""
Activity 25 - Capstone: ship a real app
A study-notes / policy Q&A assistant that combines the whole sprint:
  RAG (answers from the handbook) + a tool (calculator) + memory (remembers you) +
  evals-ready + observability (every call logged).
This is a runnable prototype with a short scripted demo. Run interactively with --chat.
Needs a Gemini key.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from lib import llm, tools
from lib.memory import Memory
from lib.observability import CallLog
from lib.rag import RAG

ROOT = os.path.dirname(os.path.dirname(__file__))
OUT = os.path.join(ROOT, "outputs")


class Assistant:
    def __init__(self):
        text = open(os.path.join(ROOT, "data", "handbook.md"), encoding="utf-8").read()
        self.rag = RAG().add(text, "handbook.md").build()
        self.mem = Memory(path=os.path.join(OUT, "act25_memory.json"))
        self.log = CallLog(os.path.join(OUT, "act25_calls.log.jsonl"))

    def ask(self, q):
        # 1) remember any "my name is X" style fact (cheap, no LLM)
        m = re.search(r"my name is (\w+)", q, re.I)
        if m:
            self.mem.remember("name", m.group(1))
        # 2) tool: if it's a clean arithmetic expression, use the calculator
        calc = re.search(r"(\d[\d\.\s]*[\+\-\*/][\d\.\s\+\-\*/\(\)]*\d)", q)
        if calc:
            res = tools.calculator(calc.group(1).strip())
            if "result" in res:                       # only trust a clean evaluation
                return f"(calculator) {calc.group(1).strip()} = {res['result']}"
        # 3) RAG over the handbook, grounded, with memory in the prompt
        hits = self.rag.retrieve(q, k=3)
        if not hits or hits[0][1] < 0.15:
            return "That's not covered in the handbook."
        ctx = "\n".join(f"[chunk {c.idx}] {c.text}" for c, _ in hits)
        facts = self.mem.context_block()
        prompt = (f"{facts}\n\nAnswer the question using ONLY this handbook context; cite [chunk N]. "
                  f"If absent, say it's not in the handbook.\n\nCONTEXT:\n{ctx}\n\nQ: {q}")
        ans = self.log.chat(prompt, tag=q[:25], temperature=0)
        self.mem.add_turn("user", q); self.mem.add_turn("assistant", ans)
        return ans.strip()


README = """# Capstone - Handbook Q&A Assistant

**What it is:** a grounded Q&A assistant over a company handbook. Ask about leave, remote work,
expenses, reviews - it answers ONLY from the document and cites the chunk, remembers your name,
and does arithmetic with a real tool. Every model call is logged for observability.

**Concept stack used:** RAG (chunk -> embed -> retrieve -> grounded answer) | tool use (calculator)
| memory (durable facts) | observability (JSONL call log) | refusal on out-of-scope.

**Run it:**  `python activities/act25_capstone.py`  (scripted demo)
            `python activities/act25_capstone.py --chat`  (interactive)
"""


def demo():
    bot = Assistant()
    print("=" * 70); print("CAPSTONE DEMO - Handbook Q&A Assistant"); print("=" * 70)
    for q in ["Hi, my name is Dilip. How many annual leave days do I get?",
              "If I carry over 6 days and accrue 18, what's 6 + 18?",
              "What's the parental leave policy?"]:           # out-of-scope -> refuse
        print(f"\nYou: {q}\nBot: {bot.ask(q)}")
    print(f"\n{bot.log.summary()}")
    with open(os.path.join(ROOT, "CAPSTONE.md"), "w", encoding="utf-8") as f:
        f.write(README)
    print("Shipped: CAPSTONE.md + call log outputs/act25_calls.log.jsonl")


def chat():
    bot = Assistant()
    print("Handbook assistant ready. Ask about leave, remote work, expenses. Ctrl-C to quit.")
    while True:
        try:
            q = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nbye"); break
        if q:
            print("Bot:", bot.ask(q))


if __name__ == "__main__":
    if not llm.have_key():
        print("[no key] Add a Gemini key in .env, then run the capstone.")
        sys.exit(0)
    chat() if "--chat" in sys.argv else demo()
