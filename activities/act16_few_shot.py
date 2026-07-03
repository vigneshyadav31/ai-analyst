"""
Activity 16 - Teach by example (few-shot classification)
No training data, just 3 labelled examples. Classify 15 support tickets from the examples alone,
then compare to a zero-shot attempt (no examples) to measure how much the examples helped.
Boss mode: add a 4th category mid-task with one example and see if it adapts without retraining.
Needs a Gemini key.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from lib import llm

CATEGORIES = ["Billing", "Technical", "Account"]
EXAMPLES = {
    "Billing": "I was charged twice this month, please refund the duplicate.",
    "Technical": "The app crashes every time I tap the export button.",
    "Account": "I can't log in, the password reset email never arrives.",
}
TICKETS = [
    "My invoice shows the wrong amount, can you fix it?",
    "The dashboard is stuck on a loading spinner forever.",
    "How do I change the email address on my profile?",
    "You billed me after I cancelled - I want my money back.",
    "Video calls drop after exactly five minutes every time.",
    "I never received my receipt for last week's payment.",
    "Two-factor codes aren't being sent to my phone.",
    "Can I upgrade from the monthly plan to annual?",
    "The site throws a 500 error when I save settings.",
    "My card was declined but I was still charged.",
    "I want to delete my account permanently.",
    "Export to PDF produces a blank file.",
    "Why is there a $9 fee I don't recognise on my statement?",
    "The mobile app won't sync with the desktop version.",
    "I'm locked out after too many login attempts.",
]
# rough ground truth for measuring (B=Billing, T=Technical, A=Account)
TRUTH = ["Billing", "Technical", "Account", "Billing", "Technical", "Billing", "Account",
         "Billing", "Technical", "Billing", "Account", "Technical", "Billing", "Technical", "Account"]


def classify(tickets, categories, examples):
    ex_block = "\n".join(f"- {c}: \"{t}\"" for c, t in examples.items()) if examples else "(none given)"
    numbered = "\n".join(f"{i}. {t}" for i, t in enumerate(tickets))
    prompt = (
        f"Classify each support ticket into exactly one of: {', '.join(categories)}.\n\n"
        f"Labelled examples:\n{ex_block}\n\n"
        f"Tickets:\n{numbered}\n\n"
        "Return a JSON array of objects [{\"index\":int,\"category\":str}] in order."
    )
    return llm.chat_json(prompt, temperature=0)


def accuracy(preds, truth):
    by_i = {p["index"]: p["category"] for p in preds}
    hits = sum(1 for i, t in enumerate(truth) if by_i.get(i) == t)
    return hits / len(truth)


if not llm.have_key():
    print("[no key] Add a Gemini key in .env to run this classification activity.")
    sys.exit(0)

few = classify(TICKETS, CATEGORIES, EXAMPLES)
zero = classify(TICKETS, CATEGORIES, {})        # no examples
few_acc, zero_acc = accuracy(few, TRUTH), accuracy(zero, TRUTH)

print("=" * 70); print("SHIP THIS - classified table (few-shot)"); print("=" * 70)
by_i = {p["index"]: p["category"] for p in few}
print(f"  {'#':>2}  {'category':<10} ticket")
for i, t in enumerate(TICKETS):
    print(f"  {i:>2}  {by_i.get(i,'?'):<10} {t[:50]}")
print(f"\nFew-shot accuracy: {few_acc:.0%}   |   Zero-shot accuracy: {zero_acc:.0%}")
print(f"Three examples moved accuracy by {(few_acc-zero_acc)*100:+.0f} points - they pin down the "
      f"boundary cases (e.g. 'charged after cancel' = Billing, not Account).")

# ---- BOSS MODE: add a 4th category mid-task with one example ----
new_cats = CATEGORIES + ["Feature Request"]
new_ex = {**EXAMPLES, "Feature Request": "It would be great if you added a dark mode."}
extra = ["Please add support for exporting to Excel.", "Can you build a Spanish version of the app?"]
boss = classify(extra, new_cats, new_ex)
print("\nBOSS MODE - new category added mid-task, no retraining:")
for p in boss:
    print(f"   '{extra[p['index']]}' -> {p['category']}")

with open(os.path.join(os.path.dirname(os.path.dirname(__file__)), "outputs", "act16_classified.json"),
          "w", encoding="utf-8") as f:
    json.dump({"few_shot": few, "few_acc": few_acc, "zero_acc": zero_acc}, f, indent=2)
print("\nSaved -> outputs/act16_classified.json")
