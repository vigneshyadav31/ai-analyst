"""
Activity 21 - The extraction pipeline
Turn a folder of messy documents into one tidy spreadsheet. We define target fields, loop over
each document extracting strict JSON, append to a CSV, and flag anything that couldn't be parsed.
Boss mode: a deliberately broken document that the pipeline handles gracefully instead of crashing.
Needs a Gemini key.
"""
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from lib import llm

ROOT = os.path.dirname(os.path.dirname(__file__))
OUT = os.path.join(ROOT, "outputs")

# a small 'folder' of messy invoices - varied formats on purpose, plus one broken doc
DOCS = {
    "inv_001.txt": "ACME Corp\nInvoice #A-1042  Date: 2025-03-14\nWidgets x10 @ 50 = 500\n"
                   "Shipping 75\nTOTAL DUE: INR 575",
    "inv_002.txt": "Bill from: Bright Supplies Ltd | 19 Apr 2025\nDesc: Paper reams (20), Rs 40 each\n"
                   "Subtotal 800, GST 144, Grand total 944",
    "inv_003.txt": "TechMart receipt 2025/05/02\n USB-C cable  299\n Mouse 699\n Keyboard 1499\n"
                   " amount payable: 2497",
    "broken.txt": "asdkjh ###  this is not an invoice at all, just random notes about lunch",
}

FIELDS = ["file", "vendor", "date", "total", "currency", "n_line_items", "parse_ok"]
SYSTEM = ("Extract invoice fields as JSON: {vendor:str, date:str (ISO if possible), total:number, "
          "currency:str, line_items:[{desc:str, amount:number}], is_invoice:bool}. "
          "If the text is NOT an invoice, set is_invoice=false and total=0.")


def extract(text):
    return llm.chat_json(f"Extract fields from this document:\n\n{text}", system=SYSTEM, temperature=0)


if not llm.have_key():
    print("[no key] Add a Gemini key in .env. Target fields:", FIELDS)
    sys.exit(0)

rows, flagged = [], []
print("Processing the document folder...\n")
for fname, text in DOCS.items():
    try:
        d = extract(text)
        ok = bool(d.get("is_invoice")) and d.get("total", 0) > 0
        rows.append({"file": fname, "vendor": d.get("vendor"), "date": d.get("date"),
                     "total": d.get("total"), "currency": d.get("currency"),
                     "n_line_items": len(d.get("line_items") or []), "parse_ok": ok})
        status = "ok" if ok else "FLAGGED (not a valid invoice)"
        if not ok:
            flagged.append(fname)
        print(f"  {fname:12s} -> {status}  vendor={d.get('vendor')!r} total={d.get('total')}")
    except Exception as e:
        flagged.append(fname)
        rows.append({"file": fname, "vendor": None, "date": None, "total": None,
                     "currency": None, "n_line_items": 0, "parse_ok": False})
        print(f"  {fname:12s} -> ERROR handled gracefully: {type(e).__name__}")

csv_path = os.path.join(OUT, "act21_invoices.csv")
with open(csv_path, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=FIELDS)
    w.writeheader(); w.writerows(rows)

print("\n" + "=" * 60)
print(f"SHIP THIS: {len(DOCS)} docs -> 1 clean CSV ({sum(r['parse_ok'] for r in rows)} valid invoices).")
print(f"Flagged (couldn't parse as invoice): {flagged}")
print(f"Saved -> outputs/act21_invoices.csv")
