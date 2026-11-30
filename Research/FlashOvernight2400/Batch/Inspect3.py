"""Inspect Theory/Scan rows and Matrix/Current.json for per-key floor data."""
import json, sys
from pathlib import Path
sys.set_int_max_str_digits(0)
R = Path(r"E:\PerfectNumbers\Research")

d = json.loads((R / "DualKeyBreakthrough2400/Theory/Scan.json").read_text())
print("cap", d.get("cap"), "rows", len(d["rows"]))
for r in d["rows"][:6]:
    print(json.dumps(r, ensure_ascii=False)[:400])
print("...")
keys = [(r.get("key") if "key" in r else None) for r in d["rows"]]

c = json.loads((R / "UnifiedEvening2400/Matrix/Current.json").read_text())
print("Current top:", list(c.keys())[:20] if isinstance(c, dict) else type(c))
s = json.dumps(c, ensure_ascii=False)
print("len", len(s))
print(s[:1500])
