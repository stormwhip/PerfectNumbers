import json
from pathlib import Path
H=Path("Research/AstraFinalAfternoon2400/Overnight31Two")
db=json.loads((H/"ecpp_harvest.json").read_text())
keys=sorted(int(k) for k in db)
(H/"ecpp_keys.txt").write_text("\n".join(map(str,keys)))
print("keys",len(keys))
