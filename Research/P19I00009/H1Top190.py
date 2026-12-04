"""Coupled three-adic return bounds on all 18 remaining pairs at v3=190."""
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from H1Top192 import F,S,load,project


def run():
    assert __debug__
    prior,orig=load('H1LeastPrimeExactReceipt.json'),load('H1F18Receipt.json')
    assert prior['scope']==orig['scope']==[18,1] and 190 in orig['v3_open'] and F[S]==1 and S%4==1
    rows,=[live for e,dead,live in prior['complements'] if e==190]
    assert len(rows)==len({q for q,_ in rows})==13 and sum(len(hs) for q,hs in rows)==18
    res=project(190,rows,orig['conditional_bans'])
    assert [(r['prime'],r['exponent']) for r in res]==[(p,e) for p,hs in rows for e in hs]
    live=[[r['prime'],r['exponent']] for r in res if not r['cut']]
    gone=[[r['prime'],r['exponent']] for r in res if r['cut']]
    lost=sorted({p for p,e in gone}-{p for p,e in live})
    return dict(scope=[18,1,190],rows=res,remaining=live,excluded=gone,lost_labels=lost)


if __name__=='__main__':
    z=run()
    if '--check' in sys.argv:assert z==load('H1Top190Receipt.json')
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
