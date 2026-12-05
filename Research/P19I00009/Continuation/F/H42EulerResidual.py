"""Three newly factored fixed-Euler outputs under the h42 primary exponent one."""
import sys,json
from pathlib import Path
from math import prod
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import H42One as H
from Close22 import exact_split,close_leaf
FS={2:(3,7,509293,1438808966941),6:(29,132749807,116265894044020421,8141157947248201820370861051611),10:(23,727,8779,376876963,688836857677,934932932900429,24218484593070669148157969568450295147574924077223333),12:(59283341261,909595034898577,246240832476291039117404511989668252980976002828915946742168950642738472483862021421432253)}


def setup(e):
    _,_,d=H.setup();r=d[e][0]['rows'];p=H.F.Q;s=[12,42,H.F.P,1,p,e];assert r[p]==e and r[H.F.P]==1
    fs=FS[e];old=H.O.owner_registry();ec=H.registry((HERE/'H42EulerPrimesNew.json',));H.O.owner_registry=lambda:lambda t:old(t) or ec(t)
    assert prod(fs)==H.F.R.C.sigma(p,e) and all(H.O.owner_registry()(q) for q in fs)
    return r,s,(*H.F.HINTS,*fs),fs[-1]


def check(e):
    r,s,h,p=setup(e);dom={6:list(range(2,15,2)),10:[2,4,6,8],12:[2,4]}[e];ax=exact_split(r,p,dom);kids=[]
    for j in dom:
        rr={**r,p:j};ss=s+[p,j]
        if (e,j)==(6,2):
            fs=(223,1157839,256696131738114844641189621233943060158467064090957989);q=fs[-1];old=H.O.owner_registry();ec=H.registry((HERE/'H42EulerSquareNew.json',));H.O.owner_registry=lambda:lambda t:old(t) or ec(t)
            assert prod(fs)==H.F.R.C.sigma(p,2) and all(H.O.owner_registry()(t) for t in fs)
            sub=exact_split(rr,q,[2,4,6,8]);leaves=[close_leaf({**rr,q:k},ss+[q,k],(*h,*fs)) for k in sub['spectrum']];assert all(v['closed'] for v in leaves)
            kids.append(dict(scope=ss,split=sub,closed=True,leaves=leaves))
        else:kids.append(close_leaf(rr,ss,h))
    assert all(v['closed'] for v in kids);return dict(scope=s,closed=True,split=ax,leaves=kids)


if __name__=='__main__':print(json.dumps(check(int(sys.argv[1]))))
