"""
Activity 14 - Read the picture (VLM / multimodal extraction)
Half the world's data is locked in images. We MAKE a sales bar chart with known numbers, then ask
the vision model to read every value into a table - and because we know the truth, we can score it.
Boss-ish: the model is told to flag anything it is unsure about.
Needs a Gemini key (vision).
"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from lib import llm

ROOT = os.path.dirname(os.path.dirname(__file__))
IMG = os.path.join(ROOT, "images")
os.makedirs(IMG, exist_ok=True)

# ground truth - we draw it, so we can grade the model
TRUTH = {"Jan": 42, "Feb": 55, "Mar": 38, "Apr": 71, "May": 64, "Jun": 49}
chart_path = os.path.join(IMG, "act14_sales_chart.png")
fig, ax = plt.subplots(figsize=(7, 4.5))
bars = ax.bar(TRUTH.keys(), TRUTH.values(), color="#2980b9")
ax.bar_label(bars, fmt="%d")
ax.set_title("Monthly Sales 2025 (units, thousands)", fontweight="bold")
ax.set_ylabel("Units (000s)")
plt.tight_layout(); plt.savefig(chart_path, dpi=110); plt.close()
print(f"Made a chart with known values -> images/act14_sales_chart.png\n")

if not llm.have_key():
    print("[no key] Add a Gemini key in .env to run the vision extraction.")
    sys.exit(0)

from google.genai import types

with open(chart_path, "rb") as f:
    img_part = types.Part.from_bytes(data=f.read(), mime_type="image/png")

prompt = ("Read this bar chart. Extract every month and its value into JSON: "
          '{"rows":[{"label":str,"value":number,"unsure":bool}], "title":str}. '
          "Set unsure=true for any bar whose value you had to guess.")
# route through llm.generate so it rotates across models if one is quota-blocked
resp = llm.generate([img_part, prompt],
                    types.GenerateContentConfig(response_mime_type="application/json", temperature=0))
data = json.loads(resp.text)

print("=" * 60); print("SHIP THIS - extracted table + accuracy check"); print("=" * 60)
print(f"  model read title: {data.get('title')!r}\n")
print(f"  {'month':<6}{'extracted':>10}{'truth':>8}{'match':>8}{'unsure':>8}")
correct = 0
for row in data["rows"]:
    label, val = row["label"][:3], row.get("value")
    truth = TRUTH.get(label)
    match = (truth is not None and abs(val - truth) < 0.5)
    correct += match
    print(f"  {label:<6}{val:>10}{str(truth):>8}{('YES' if match else 'no'):>8}"
          f"{str(row.get('unsure', False)):>8}")
print(f"\nAccuracy: {correct}/{len(TRUTH)} values read correctly from the image "
      f"({correct/len(TRUTH):.0%}).")

with open(os.path.join(ROOT, "outputs", "act14_extracted.json"), "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2)
print("Saved -> outputs/act14_extracted.json")
