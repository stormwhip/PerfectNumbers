import gzip, json, sys
from pathlib import Path
from math import prod, gcd
P=Path("Research/AstraFinalAfternoon2400/ThirtyOne")
p = json.loads(gzip.decompress((P/"Certificate2Extended.json.gz").read_bytes()))
n=p["cases"]["16"]
print("head",n["head"],"roots",n["roots"],"owners",len(n["owners"]))
print("owners",n["owners"])
print("ecpp entries",len(p["ecpp"]))
# count sizes
import collections
c=collections.Counter(len(str(int(k))) for k in p["ecpp"])
print("ecpp digit histogram", sorted(c.items())[:20])
print("max ecpp digits", max(len(str(int(k))) for k in p["ecpp"]))
