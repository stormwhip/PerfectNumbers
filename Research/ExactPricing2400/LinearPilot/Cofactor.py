"""Transfer a cold verified small-owner mass bound to exact cofactor windows."""
import argparse,json,sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
from time import perf_counter

H=Path(__file__).resolve().parent
R=H.parents[1]
sys.path[:0]=[str(H),str(R/'Dec02Frontier2400'),str(R/'DualKeyBreakthrough2400'/'Theory')]
from VerifyScaled31 import v
import PowerCofactor as F
from ReverseJoin31 import join
from SmallBudget import MIN_EULER,verify,need


@lru_cache(None)
def windows(K,Q):
    original=F.K
    try:
        F.K=K
        return v.census_squarefree_upgraded(Q)
    finally:
        F.K=original


def work(item):
    q,U=item;ell,c,a=q
    Z=F.A if ell==269 else F.C
    w=perf_counter()
    # We first prefer the narrower cofactor/emitter arithmetic via degree.
    assert a!=0
    left=v.ceil_iroot((Z+U**a-1)//U**a,c)
    right=F.root(Z//F.R**a,c)
    if right-left<U-F.R:
        lo,hi,b,e=left,right,c,a
    else:
        lo,hi,b,e=F.R,U,a,c
    def run(lo,hi,b,e):
        return join(Z,ell,b,e,lo,hi,F.P,list_cap=16_000_000,
                    cost_cap={11:1_700_000_000,17:330_000_000}.get(c,180_000_000))
    out=run(lo,hi,b,e)
    if not out['excluded'] and out.get('reason')=='budget' and b==c:
        lo,hi,b,e=F.R,U,a,c
        out=run(lo,hi,b,e)
    print(q,U,b,lo,hi,out,perf_counter()-w,flush=True)
    return {'key':q,'U':U,'power':b,'lower':lo,'upper':hi,'result':out}


def execute(K,Q,extra,workers):
    met=verify(K,extras=extra,eu_min=Q)
    old=windows(10**56,Q)
    new=windows(K,Q)
    need(new.keys()<=old.keys() and all(u<=old[k] for k,u in new.items()),'not a subwindow of historical comparison')
    print('mass certificate',met,'historical windows',len(old),'new windows',len(new),flush=True)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        tests=list(pool.map(work,sorted(new.items())))
    return dict(threshold=str(Q),K=str(K),old=len(old),new=len(new),mass=met,
                all_excluded=all(s['result']['excluded'] for s in tests),tests=tests)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--exponent',type=int,default=580)
    ap.add_argument('--factor',type=int,default=1)
    ap.add_argument('--budget',type=int,default=72)
    ap.add_argument('--workers',type=int,default=3)
    ap.add_argument('--out',type=Path)
    ap.add_argument('--compare',type=Path,help='require exact agreement with a frozen receipt')
    a=ap.parse_args()
    p=H/'SmallFactors.json'; m={(r,h):u for r,h,u in json.loads(p.read_bytes())}
    obj=execute(10**a.budget,a.factor*10**a.exponent,m,a.workers)
    if a.out:a.out.write_text(json.dumps(obj,indent=1)+'\n',encoding='ascii')
    if a.compare:need(json.loads(json.dumps(obj))==json.loads(a.compare.read_bytes()),'cutoff receipt mismatch')
    need(obj['all_excluded'],'unresolved cutoff window')
    print('COMPLETE',obj['new'])
