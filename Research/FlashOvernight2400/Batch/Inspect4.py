"""Dump Theory/Scan 44 keys compactly."""
import json, sys
from pathlib import Path
sys.set_int_max_str_digits(0)
R = Path(r"E:\PerfectNumbers\Research")
d = json.loads((R / "DualKeyBreakthrough2400/Theory/Scan.json").read_text())
for r in d["rows"]:
    print(f"{r['p']},{r['e']}|old={r['old']}|new={r['new']}|base={r['base']}|oldfloor={r['old_floor']}|newfloor={r['new_floor']}|closed={r['closed']}")
