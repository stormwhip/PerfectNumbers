"""Exact last surviving A22 square, with an authenticated 987900542491 axis."""
import json,sys,subprocess
from pathlib import Path
from math import prod
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from Anchor3169Split import assess,H,R,E,O,BASE,FACTORS,exact_split

S=BASE+[2,3348577,2,3737657091169,2]
Q=987900542491
FACTS=(3,181,26042690887,Q)

def work(price):
    _,_,fixed=H.K.setup();rg=O.owner_registry()
    zz=json.loads(subprocess.check_output([sys.executable,'-I','-S','-B',str(H.HERE/'H6Parent.py'),'22','2']))
    assert zz['scope']==BASE[:5]
    r={**dict(zz['rows']),61:2,97:2,3169:2,3348577:2,3737657091169:2}
    assert R.C.sigma(3169,2)==3*3348577 and R.C.sigma(3348577,2)==3*3737657091169
    assert R.C.sigma(3737657091169,2)==prod(FACTS) and all(rg(p) for p in FACTS)
    h=(*fixed,*FACTS,37,61,97,3169,13,3);ax=exact_split(r,Q,E.split(r,Q))
    ls=[assess({**r,Q:i},S+[Q,i],h) for i in ax['spectrum']] if price else []
    rem=[S+[Q,j] for j in ax['spectrum'] if not price or not next(w['closed'] for w in ls if w['scope'][-1]==j)]
    print('remaining', [w[-1] for w in rem],flush=True,file=sys.stderr)
    return dict(scope=S,split=ax,leaves=ls,closed=not rem,remaining=rem)

if __name__=='__main__':assert __debug__;print(json.dumps(work(sys.argv[1:]==['--price']),sort_keys=True))
