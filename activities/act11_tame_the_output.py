"""
Activity 11 - Tame the output (strict JSON from messy reviews)
Force the model to turn free-text reviews into strict, machine-readable JSON matching a schema.
Boss mode: a confidence field + a rule for when to say 'unsure' (tested on a sarcastic review).
Needs a Gemini key.
"""
import json
import os
import sys
from enum import Enum
from typing import List

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from lib import llm

OUT = os.path.join(os.path.dirname(os.path.dirname(__file__)), "outputs")

REVIEWS = [
    "Battery lasts two days and the screen is gorgeous. Best phone I've owned.",
    "Arrived cracked. Support ignored three emails. Never buying here again.",
    "It's fine. Does what it says, nothing special, slightly overpriced.",
    "The camera is incredible but it overheats playing games for 20 min.",
    "Setup took forever and the manual was useless, but it works now.",
    "Oh sure, AMAZING - if you LOVE waiting 45 minutes for it to boot.",  # sarcastic
    "Five stars, would recommend to anyone who asks. Fast shipping too.",
    "Stopped charging after a week. Clearly a lemon. Requesting refund.",
    "Decent sound, weak bass. Good for podcasts, not for music.",
    "I have mixed feelings - love the design, hate the battery life.",
]


def build_schema():
    """Strict schema via pydantic so the SDK validates structure for us."""
    from pydantic import BaseModel

    class Sentiment(str, Enum):
        positive = "positive"; negative = "negative"; mixed = "mixed"; unsure = "unsure"

    class ReviewParse(BaseModel):
        review_index: int
        sentiment: Sentiment
        topics: List[str]
        rating: int            # 1-5 inferred
        would_recommend: bool
        confidence: float      # 0-1; BOSS MODE
    return ReviewParse, list


SYSTEM = (
    "You extract structured data from product reviews. Rules: rating is your best 1-5 guess. "
    "topics are short noun phrases (e.g. 'battery', 'customer support'). "
    "BOSS RULE: if the review is sarcastic, contradictory or vague, set confidence below 0.5 and "
    "use sentiment 'unsure' rather than guessing. Return one object per review, in order."
)


def validate(obj, i):
    ok = (obj["sentiment"] in {"positive", "negative", "mixed", "unsure"}
          and 1 <= obj["rating"] <= 5 and isinstance(obj["topics"], list)
          and 0 <= obj["confidence"] <= 1)
    return ok


if not llm.have_key():
    print("[no key] Add a Gemini key in .env to run. The enforced schema is:")
    print("  { review_index:int, sentiment:positive|negative|mixed|unsure, topics:[str],")
    print("    rating:1-5, would_recommend:bool, confidence:0-1 }")
    sys.exit(0)

Model, _ = build_schema()
numbered = "\n".join(f"[{i}] {r}" for i, r in enumerate(REVIEWS))
parsed = llm.chat_json(
    f"Parse these {len(REVIEWS)} reviews into the schema, one object each:\n\n{numbered}",
    schema=list[Model], system=SYSTEM,
)
data = [p.model_dump() if hasattr(p, "model_dump") else p for p in parsed]

print("=" * 70); print("SHIP THIS - strict JSON for all reviews"); print("=" * 70)
all_valid = True
for i, obj in enumerate(data):
    obj.setdefault("review_index", i)
    valid = validate(obj, i)
    all_valid &= valid
    flag = "OK " if valid else "BAD"
    print(f"[{flag}] {json.dumps(obj, ensure_ascii=False)}")

with open(os.path.join(OUT, "act11_reviews.json"), "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)

sarc = data[5]
print(f"\nSarcasm test (review #5): sentiment='{sarc['sentiment']}', "
      f"confidence={sarc['confidence']} -> the 'unsure/low-confidence' rule "
      f"{'caught it' if sarc['confidence'] < 0.5 or sarc['sentiment']=='unsure' else 'did NOT catch it'}.")
print(f"\nAll {len(data)} parsed as valid JSON: {all_valid}.  Saved -> outputs/act11_reviews.json")
