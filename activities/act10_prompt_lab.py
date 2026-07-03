"""
Activity 10 - The prompt lab
One task, five prompt styles (vague / specific / role / few-shot / step-by-step). Run them all,
let an LLM judge score each 1-5 against a rubric, rank them, and keep the winning pattern as a
reusable fill-in-the-blank template.
Needs a Gemini key for the live run; always writes the reusable template.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from lib import llm

OUT = os.path.join(os.path.dirname(os.path.dirname(__file__)), "outputs")

TASK = "Summarise the contract clause below into exactly 3 bullet points a non-lawyer understands."
CLAUSE = (
    "The Party of the First Part shall indemnify and hold harmless the Party of the Second Part "
    "from any and all claims, liabilities, damages and expenses, including reasonable attorneys' "
    "fees, arising out of or resulting from the performance of this Agreement, except to the extent "
    "such claims arise from the gross negligence or wilful misconduct of the Party of the Second Part."
)

PROMPTS = {
    "1-vague": f"{CLAUSE}\n\nWhat does this mean?",
    "2-specific": f"{TASK}\n\nClause:\n{CLAUSE}\n\nUse plain English, max 15 words per bullet.",
    "3-role": (
        "You are a friendly lawyer explaining contracts to a small-business owner with no legal "
        f"training.\n\n{TASK}\n\nClause:\n{CLAUSE}"
    ),
    "4-few-shot": (
        f"{TASK} Follow the style of this example.\n\n"
        "EXAMPLE CLAUSE: 'Either party may terminate with 30 days written notice.'\n"
        "EXAMPLE OUTPUT:\n- Either side can end the deal.\n- You must tell the other in writing.\n"
        "- Give at least 30 days' notice.\n\n"
        f"NOW DO THIS CLAUSE:\n{CLAUSE}"
    ),
    "5-step-by-step": (
        f"{TASK}\n\nClause:\n{CLAUSE}\n\n"
        "First, silently identify who promises what to whom and the key exception. "
        "Then write the 3 bullets. Output only the bullets."
    ),
}

RUBRIC = ("Score 1-5 on: plain-language (a non-lawyer gets it), correctness (matches the clause, "
          "incl. the exception), and format (exactly 3 bullets). Return just a number 1-5.")

# reusable template distilled from the winning patterns (role + specificity + few-shot)
TEMPLATE = """# Reusable prompt template (the pattern that wins)

You are a {ROLE} explaining {DOMAIN} to {AUDIENCE} with no specialist training.

TASK: {TASK_IN_ONE_LINE}.
CONSTRAINTS: {FORMAT, e.g. "exactly 3 bullets, max 15 words each, plain English"}.

EXAMPLE INPUT: {SHORT_EXAMPLE_INPUT}
EXAMPLE OUTPUT:
{SHORT_EXAMPLE_OUTPUT}

NOW DO THIS:
{REAL_INPUT}

Why it wins: role sets the voice, constraints set the shape, the example removes ambiguity about
format. Fill the {BLANKS} and reuse for any "explain/condense X for audience Y" job.
"""
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "act10_winning_template.md"), "w", encoding="utf-8") as f:
    f.write(TEMPLATE)
print("Reusable template -> outputs/act10_winning_template.md\n")

if not llm.have_key():
    print("[no key] Showing the five prompt styles (add a Gemini key in .env to run + auto-score):\n")
    for name, p in PROMPTS.items():
        print(f"--- {name} ---\n{p}\n")
    sys.exit(0)

print("Running all five prompts and scoring each (LLM-as-judge)...\n")
results = []
for name, prompt in PROMPTS.items():
    answer = llm.chat(prompt, temperature=0.3)
    score_raw = llm.chat(f"{RUBRIC}\n\nCLAUSE:\n{CLAUSE}\n\nSUMMARY TO GRADE:\n{answer}", temperature=0)
    try:
        score = int("".join(c for c in score_raw if c.isdigit())[:1])
    except (ValueError, IndexError):
        score = 0
    results.append((name, score, answer.strip()))

results.sort(key=lambda r: -r[1])
print("=" * 70); print("SHIP THIS - ranked prompt table"); print("=" * 70)
for rank, (name, score, ans) in enumerate(results, 1):
    print(f"\n#{rank}  [{name}]  score {score}/5")
    print("   " + ans.replace("\n", "\n   "))
print(f"\nWinner: {results[0][0]}. Reusable pattern saved to outputs/act10_winning_template.md")
