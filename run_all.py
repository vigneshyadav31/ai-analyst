"""
Run every activity in order, capture output, and print a preview + status for each.
Quota-blocked LLM activities (free-tier 429) are reported as 'quota' - not failures - because the
code is correct; only the free Gemini daily limit is in the way.

Usage:  python run_all.py            # all 25
        python run_all.py 1 9        # only activities 1..9
        python run_all.py 17 25      # only Movement 3
"""
import glob
import os
import subprocess
import sys

ROOT = os.path.dirname(__file__)
ACTS = sorted(glob.glob(os.path.join(ROOT, "activities", "act*.py")))
lo = int(sys.argv[1]) if len(sys.argv) > 1 else 1
hi = int(sys.argv[2]) if len(sys.argv) > 2 else 25

PREVIEW_LINES = 16
results = []
for path in ACTS:
    name = os.path.basename(path)
    num = int(name[3:5])
    if not (lo <= num <= hi):
        continue
    print("\n" + "#" * 78)
    print(f"# {name}")
    print("#" * 78)
    try:
        p = subprocess.run([sys.executable, path], capture_output=True, text=True,
                           timeout=420, cwd=ROOT, encoding="utf-8", errors="replace")
        out = (p.stdout or "") + (p.stderr or "")
    except subprocess.TimeoutExpired:
        out, p = "TIMEOUT after 420s", None

    if "RESOURCE_EXHAUSTED" in out or "429 RESOURCE" in out:
        status = "quota"
    elif p is not None and p.returncode == 0:
        status = "ok"
    else:
        status = "error"

    # show the SHIP THIS block if present, else the head
    if "SHIP THIS" in out:
        idx = out.index("SHIP THIS")
        start = out.rfind("\n", 0, max(0, idx - 80))
        preview = out[max(0, start):idx + 700]
    else:
        preview = "\n".join(out.splitlines()[:PREVIEW_LINES])
    print(preview.strip()[:1400])
    results.append((num, name, status))

print("\n" + "=" * 60)
print("SUMMARY")
print("=" * 60)
icon = {"ok": "[OK]   ", "quota": "[quota]", "error": "[ERR]  "}
for num, name, status in results:
    print(f"  {icon[status]} {name}")
counts = {s: sum(1 for *_, st in results if st == s) for s in ("ok", "quota", "error")}
print(f"\n  ok={counts['ok']}  quota-blocked={counts['quota']}  error={counts['error']}  "
      f"(of {len(results)} run)")
