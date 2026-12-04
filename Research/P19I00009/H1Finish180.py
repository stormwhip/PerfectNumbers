"""Exact exponent split and coupled return finish at height 180."""
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from H1LeastPrimeExact import project as split,load
from H1Top192 import project as coupled


def run():
    assert __debug__
    par=load('H1Top180Receipt.json'); orig=load('H1F18Receipt.json')
    assert par['scope']==[18,1,180] and orig['scope']==[18,1] and 180 in orig['v3_open']
    assert len({p for p,w,n in par['results']})==len(par['results'])==par['prior']==123
    todo=par['remaining']; assert todo==[p for p,w,n in par['results'] if w<0] and len(todo)==18
    detail=split((180,),{180:todo}); (h,dead,live),=detail['complements']
    assert h==180 and set(todo)==set(dead)|{p for p,_ in live} and len(dead)+len(live)==len(todo)
    rows=coupled(180,live,orig['conditional_bans']); assert [(r['prime'],r['exponent']) for r in rows]==[(q,e) for q,hs in live for e in hs]
    left=[[r['prime'],r['exponent']] for r in rows if not r['cut']]
    return dict(scope=[18,1,180],exact=detail,coupled=rows,remaining=left,removed_labels=sorted(set(todo)-{q for q,e in left}))


if __name__=='__main__':
    z=run()
    if '--check' in sys.argv:assert z==load('H1Finish180Receipt.json')
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
