"""Exact exponent split on all 19 live least-prime labels at height 178."""
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from H1LeastPrimeExact import project as split,load
from H1Top192 import project as coupled


def run():
    assert __debug__
    par=load('H1Top178Receipt.json'); orig=load('H1F18Receipt.json')
    assert par['scope']==orig['scope']==[18,1] and 178 in orig['v3_open']
    b,=(x for x in par['heights'] if x['scope']==[18,1,178]); assert b['prior']==len(b['results'])==len({p for p,_,_ in b['results']})==186
    todo=b['remaining']; assert todo==[p for p,w,n in b['results'] if w<0] and len(todo)==19
    detail=split((178,),{178:todo}); (h,dead,live),=detail['complements']
    assert h==178 and set(todo)==set(dead)|{p for p,_ in live} and len(dead)+len(live)==len(todo)
    rows=coupled(178,live,orig['conditional_bans']); assert [(r['prime'],r['exponent']) for r in rows]==[(q,e) for q,hs in live for e in hs]
    left=[[r['prime'],r['exponent']] for r in rows if not r['cut']]
    return dict(scope=[18,1,178],exact=detail,coupled=rows,remaining=left,removed_labels=sorted(set(todo)-{q for q,e in left}))


if __name__=='__main__':
    z=run()
    if '--check' in sys.argv:assert z==load('H1Finish178Receipt.json')
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
