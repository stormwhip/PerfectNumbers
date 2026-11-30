"""Inspect Entries schema of master ledgers + per-key coverage extract."""
import json, gzip, sys
from pathlib import Path
sys.set_int_max_str_digits(0)
R = Path(r"E:\PerfectNumbers\Research")

def one(x, d=0, maxd=3):
    if d >= maxd:
        s = str(x)
        return type(x).__name__ + ":" + (s[:60] + "..." if len(s) > 60 else s)
    if isinstance(x, dict):
        it = list(x.items())[:20]
        return {str(k)[:50]: one(v, d + 1, maxd) for k, v in it} | ({"__len__": len(x)} if len(x) > 20 else {})
    if isinstance(x, list):
        return [one(y, d + 1, maxd) for y in x[:3]] + ([f"__len__={len(x)}"] if len(x) > 3 else [])
    s = str(x)
    return type(x).__name__ + ":" + (s[:60] + "..." if len(s) > 60 else s)

for rel in ["AstraFinalAfternoon2400/Results.json", "FinalNight2400/Results.json",
            "UnifiedEvening2400/Results.json", "JointFrontier2400/Results.json",
            "DualKeyBreakthrough2400/Results.json"]:
    p = R / rel
    d = json.loads(p.read_text(encoding="utf8"))
    print("=" * 25, rel, "top:", list(d.keys())[:12] if isinstance(d, dict) else type(d))
    if isinstance(d, dict):
        for k, v in d.items():
            if isinstance(v, list) and v and isinstance(v[0], dict):
                print(f"  [{k}] n={len(v)} example:")
                print(json.dumps(one(v[0]), ensure_ascii=False)[:900])
                break
    elif isinstance(d, list) and d and isinstance(d[0], dict):
        print("  list example:", json.dumps(one(d[0]), ensure_ascii=False)[:900])
