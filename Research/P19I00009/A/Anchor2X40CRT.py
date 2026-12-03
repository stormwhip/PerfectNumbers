"""Bounded exact grouped direct/reciprocal CRT scan for h6 anchor2 x40 only."""
from functools import cache
from itertools import product
import json
from math import gcd,prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from HighAnchor2 import solve
from PairedPrice import root
from LargeOrder import lift

@cache
def divisors(a):
    return tuple(d for d in range(3,a+1,2) if a%d==0)

@cache
def residues(p,i,a):
    assert p>a
    return tuple(z for d in divisors(a) if (p-1)%d==0 for z in lift(p,d,i))

@cache
def crtsetup(mods):
    M=prod(mods)
    return M,tuple((M//m)*pow(M//m,-1,m) for m in mods)

@cache
def nth(n,e):
    return root(n,e) if n else 0


def compute(x=40,limit=64,class_cap=4000000):
    assert x in (36,40,42)
    z,targets,blocks,budgets,merged=solve(x,windows=True)
    other_empty=(z['nonlinear_floor']>2400 and not any(z[k] for k in ('possible_internal_block_positions','named_emitter_envelopes','named_euler')) and z['emitter_pairs'][0]==0)
    if not other_empty:
        return dict(scope=[2,719850697,x],closed=False,projection=z,reports=[])
    reports=[]
    for (d,W),budget,windows in zip(blocks,budgets,merged):
        stride=2*d
        rough=next((r for r in range(stride+1,1_000_001,stride) if W%r==0),1_000_001)
        rep=dict(index=d,rough=rough,merged=len(windows),classes=0,boxes=0,divisions=0,unresolved=[],open=[],guarded=[])
        for v,q0 in sorted(windows.items()):
            active=tuple((p,i) for p,i in zip(targets,v) if i)
            mods=tuple(p**i for p,i in active)+(stride,)
            M,coeff=crtsetup(mods)
            H=M//stride; pay=budget//q0; add=pay//W
            bottom=2*q0*H//3
            for e in range(2,pay.bit_length()+1,2):
                if rough**e>pay:break
                if any(not any((p-1)%k==0 for k in divisors(e+1)) for p,i in active):continue
                lo=max(rough,nth(bottom,e)+1)
                hi=nth(pay,e)
                if lo>hi:continue
                if rep['classes']>=class_cap:
                    rep['guarded'].append([v,q0,e,'class cap']);break
                # The c interval also has its own valuations. We can relax the
                # separate compatible upper endpoints by their maximum.
                hi=min(hi,max((min(nth(W,c),nth(add,e-c)) if c<e else nth(W,c)
                               for c in range(1,e+1) if lo**c<=W),default=0))
                if lo>hi:continue
                rep['boxes']+=1
                xs=tuple(residues(p,i,e+1) for p,i in active)
                nmax=prod(map(len,xs))
                if rep['classes']+nmax>class_cap:
                    rep['guarded'].append([v,q0,e,'class cap']);break
                a,zhi=(W+hi-1)//hi,W//lo
                for parts in product(*xs):
                    r=(coeff[-1]+sum(k*u for k,u in zip(coeff,parts)))%M
                    r0=lo+(r-lo)%M
                    n0=max(0,(hi-r0)//M+1)
                    rep['classes']+=1
                    if n0>1:
                        assert gcd(r,M)==1
                        z=W*pow(r,-1,M)%M
                        z0=a+(z-a)%M
                        n1=max(0,(zhi-z0)//M+1)
                    else:n1=n0
                    direct=n0<=n1
                    first,n=(r0,n0) if direct else (z0,n1)
                    if n>limit:
                        rep['unresolved'].append([v,e,str(r),str(lo),str(hi),str(n),direct]);continue
                    for w in range(first,first+n*M,M):
                        rep['divisions']+=1
                        if W%w==0:
                            p=w if direct else W//w
                            if lo<=p<=hi:rep['open'].append([v,e,str(p),direct])
        reports.append(rep)
        print(json.dumps({k:len(v) if k in ('unresolved','open','guarded') else v for k,v in rep.items()}),file=sys.stderr,flush=True)
    return dict(scope=[2,719850697,x],limits=dict(divisions_per_class=limit,classes_per_block=class_cap),
                closed=not any(r['unresolved'] or r['open'] or r['guarded'] for r in reports),reports=reports)

if __name__=='__main__':
    assert __debug__
    assert not ('--x36' in sys.argv and '--x42' in sys.argv)
    x=36 if '--x36' in sys.argv else 42 if '--x42' in sys.argv else 40
    out=compute(x)
    if '--check' in sys.argv:
        assert out['closed'] and out==json.loads(Path(__file__).with_name(f'Anchor2X{x}CRT.json').read_bytes())
    print(json.dumps(out,separators=(',',':')))
