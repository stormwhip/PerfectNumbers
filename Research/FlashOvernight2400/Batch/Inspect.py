"""Shallow structure inspection of candidate per-key residual JSONs (no full dumps)."""
import json, gzip, sys
from pathlib import Path
sys.set_int_max_str_digits(0)
R = Path(r"E:\PerfectNumbers\Research")

def skel(o, depth=0, maxd=2):
    tag = type(o).__name__
    if depth >= maxd:
        if isinstance(o, (str, int)):
            s = str(o)
            return tag + ":" + (s[:40] + "..." if len(s) > 40 else s)
        return tag
    if isinstance(o, dict):
        items = list(o.items())[:8]
        return {str(k)[:40]: skel(v, depth + 1, maxd) for k, v in items} | ({"__len__": len(o)} if len(o) > 8 else {})
    if isinstance(o, (list, tuple)):
        return [skel(x, depth + 1, maxd) for x in list(o)[:4]] + ([f"__len__={len(o)}"] if len(o) > 4 else [])
    return tag

files = {
 "E/Domain": "DualKeyBreakthrough2400/E/Domain.json",
 "E/Closure": "DualKeyBreakthrough2400/E/Closure.json",
 "F/Certificate": "DualKeyBreakthrough2400/F/Certificate.json",
 "F/Forest238": "DualKeyBreakthrough2400/F/Forest238.json",
 "F/Status": "DualKeyBreakthrough2400/F/Status.json",
 "F/Value10Direct": "DualKeyBreakthrough2400/F/Value10Direct.json",
 "G/Certificate": "DualKeyBreakthrough2400/G/Certificate.json",
 "B/Heads1148": "DualKeyBreakthrough2400/B/Heads1148.json",
 "ElevenThirteen/ForestCoverage": "AstraFinalAfternoon2400/ElevenThirteen/ForestCoverage.json",
 "ThirtyOne/ResidualTable": "AstraFinalAfternoon2400/Overnight31Two/ResidualTable.json",
 "Theory/Scan": "DualKeyBreakthrough2400/Theory/Scan.json",
 "TwoPivots/Ledger": "UnifiedEvening2400/TwoPivots/Ledger.json",
 "Night/VerifiedKeys": "Night2400/VerifiedKeys.json",
 "Conserved/Results": "Conserved2400/Results.json",
 "Astra/Results": "AstraFinalAfternoon2400/Results.json",
 "FinalNight/Results": "FinalNight2400/Results.json",
 "UnifiedEvening/Results": "UnifiedEvening2400/Results.json",
 "JointFrontier/Results": "JointFrontier2400/Results.json",
 "Root19x358/OpenFrontier": "Root19x358/OpenFrontier.json",
 "Conserved/OpenFrontier": "Conserved2400/OpenFrontier.json",
}
for name, rel in files.items():
    p = R / rel
    print("=" * 20, name, p.exists(), p.stat().st_size if p.exists() else -1)
    if not p.exists():
        continue
    try:
        if p.suffix == ".gz":
            d = json.load(gzip.open(p))
        else:
            d = json.loads(p.read_text(encoding="utf8"))
        print(json.dumps(skel(d), ensure_ascii=False, indent=0)[:1200])
    except Exception as e:
        print("ERR", e)
