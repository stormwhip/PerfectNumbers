import sys, json, gzip
from pathlib import Path
HERE=Path("Research/AstraFinalAfternoon2400/Overnight31Two")
R=Path("Research")
sys.path[:0]=[str(R/"AstraFinalAfternoon2400/ThirtyOne"),str(R/"Session20261126")]
from Replay import B, P
sys.path.insert(0,str(HERE))
from Seal import seal, load_ecpp
# take accepted first16 forest from the pinned packet and re-seal as a one-fiber packet
pkt=json.loads(gzip.decompress((R/"AstraFinalAfternoon2400/ThirtyOne/Certificate2Extended.json.gz").read_bytes()))
n=pkt["cases"]["16"]
ecpp=load_ecpp()
# merge packet's own chains with harvest (harvest should superset)
db=dict(ecpp); db.update(pkt["ecpp"])
out=seal(16, n["roots"], n["owners"], n["head"], str(HERE/"_test16.json.gz"), ecpp_db=db)
print(json.dumps(out))
