"""Index exact residual fifth-origin pairs by actual sigma return, not q+1."""
from collections import Counter
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import NearOriginMultiplicity as m
n=m.n


def census():
    eligible = n.scope()
    prev = m.previous(eligible)
    # Reprice this small final packet to make the diagnostic boundary explicit.
    verified=m.replay()
    keys = {int(q) for q in m.baseline.data(m.FILE)}
    if len(keys)!=verified['new'] or keys & prev:
        raise ValueError('new packet did not identify exactly verified distinct bases')
    open_bases = {q: cs for q,cs in eligible.items() if q not in keys|prev}
    out = Counter(open_bases.values())
    return {'open':len(open_bases),'byActualReturn':{f'{i},{j}':v for (i,j),v in sorted(out.items())},
            'multipleReturnBases':[q for q,cs in open_bases.items() if sum(cs)>=2]}


if __name__=='__main__':
    print(json.dumps(census(),sort_keys=True))
