import gzip, json
from pathlib import Path
d = Path("Research/AstraFinalAfternoon2400/ThirtyOne")
p = json.loads(gzip.decompress((d/"Certificate2Extended.json.gz").read_bytes()))
print("keys", list(p))
print("e",p["e"],"pivot",p["pivot"],"cases",len(p["cases"]),"ecpp",len(p["ecpp"]))
ks = sorted(p["cases"], key=int)
print("first cases keys", ks[:20])
print("null cases", [k for k in ks if p["cases"][k] is None])
# show a forest case
for k in ks:
    n = p["cases"][k]
    if isinstance(n,dict) and n.get("type")=="forest":
        print("forest at first",k)
        print(json.dumps(n)[:800])
        break
# show a split case
for k in ks:
    n = p["cases"][k]
    if isinstance(n,dict) and n.get("type")=="split":
        print("split at first",k, "q=",n["q"])
        print(json.dumps(n)[:500])
        break
