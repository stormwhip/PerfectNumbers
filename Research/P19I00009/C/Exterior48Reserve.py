"""Disjoint compulsory output reserve on the post-finite h48 frontier."""
from fractions import Fraction
from functools import cache
from math import gcd, isqrt, prod
from pathlib import Path
import argparse
import json
import sys

C = Path(__file__).resolve().parent
sys.path.insert(0, str(C.parent / 'D'))
from Exterior48 import FIX, T, S, R, POOL, EXTRA, ratio_data, strip, losses, solve


def cols(prior):
    return {(j,v):(int(a),int(b)) for j,v,a,b in prior['windows']}


def blocks(ordinary, D):
    skip=FIX.keys()|ordinary.keys()
    # sigma(S,48) = Phi_7(S) Phi_49(S). The split is useful only with
    # pairwise coprimality checked after removing fixed and named bases.
    p7=R.C.sigma(S,6)
    p49=R.C.sigma(S,48)//p7
    assert p7*p49==R.C.sigma(S,48)
    parts=[strip(z,skip) for z in (R.C.sigma(T,18),p7,p49)]
    assert prod(parts)==strip(D,ordinary)
    assert all(gcd(a,b)==1 for j,a in enumerate(parts) for b in parts[j+1:])
    return parts


def lower_parity(Z, odd_limit):
    if isqrt(Z)**2==Z:return 1
    # A nonsquare has an odd-valued prime. Trying composite odds too can
    # only LOWER this certified bound on the least such prime.
    return next((d for d in range(3,odd_limit,2) if R.C.valuation(Z,d)%2),odd_limit)


@cache
def data():
    return ratio_data(FIX, POOL+EXTRA)


def project(prior, *, parity=True, parity_bounds=None):
    X,D,ext,g,k,ordinary,_,opts=data()
    parts=blocks(ordinary,D)
    factors=parity_bounds if parity_bounds is not None else [lower_parity(z,10001) if parity else 1 for z in parts]
    lows={r:min(a[1] for a in recs) for r,recs in opts.items()}; E=prod(lows.values())
    D0=prod(parts); cap=ext//E
    Y=T**g*S**k; B=R.B
    bank=losses(T,S,g,k,B//X,tuple(set(FIX)|set(ordinary)),False)[0]
    raw=Fraction(X*Y**2*prod(ordinary.values()),bank)
    reserve=min((D0//z)*(prod(factors)//f) for z,f in zip(parts,factors))
    anonymous_budget=B//(X*(D//D0)*E*reserve)
    new={}; named_count=anon_count=0
    tp=[T**i for i in range(g+1)]; sp=[S**i for i in range(k+1)]
    for (j,v),(a,b) in prior.items():
        M=tp[j]*sp[v]; q0=2*M*a-1; qhi=2*M*b-1
        solo=min(cap,int(B*M*M/raw),qhi)
        # For anonymous emitter W=r^e, qH<3W/2 and qW<=anonymous_budget.
        # Independent of the latter, N>raw*2q²/(3M²H).
        lo_H=Fraction(2*q0*q0)*raw/(3*B*M*M)
        hi_H=(3*anonymous_budget-1)//(2*q0*q0)
        anon=0
        if lo_H<=hi_H:
            for i in range(g-j+1):
                for u in range(k-v+1):
                    H=tp[i]*sp[u]
                    if lo_H<=H<=hi_H:
                        z=isqrt(min((3*anonymous_budget-1)//(2*H),int(3*B*M*M*H/(2*raw))))
                        anon=max(anon,min(solo,z))
        named=0
        for r,recs in opts.items():
            other=E//lows[r]
            for (i,u),extra,Z,cost in recs:
                if i+j>g or u+v>k:continue
                z=min(solo,ext//(other*extra),int(B*M*M*ordinary[r]/(raw*cost)),Z//((-Z)%M or M))
                named=max(named,z)
        anon_count+=anon>=q0; named_count+=named>=q0
        bnew=min(b,(max(anon,named)+1)//(2*M))
        if bnew%2==0:bnew-=1
        while a<=bnew and gcd(bnew,T*S)>1:bnew-=2
        if a<=bnew:new[j,v]=a,bnew
    return dict(remaining=len(new),strict_shrinks=sum(prior[k]!=v for k,v in new.items()),
                excluded=[list(k) for k in sorted(prior.keys()-new.keys())],
                anonymous_coordinates=anon_count,named_coordinates=named_count,
                sizes=[len(str(z))-1 for z in parts], parity=factors,
                reserve_floor=len(str(reserve))-1,
                windows=[[j,v,str(a),str(b)] for (j,v),(a,b) in sorted(new.items())])


def main():
    assert __debug__
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true'); parser.add_argument('--windows',action='store_true')
    parser.add_argument('--cold-input',action='store_true',help='rebuild priced and finite predecessor with GMP')
    args=parser.parse_args()
    path=C/'Exterior48FiniteReceipt.json'
    finite=json.loads(path.read_bytes())
    pool=cols(json.loads((C.parent/'D/Exterior48ExtraOwner.json').read_bytes()))
    if args.cold_input:
        import subprocess
        _, rebuilt,_=solve(POOL+EXTRA); assert rebuilt==pool
        subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(C/'Exterior48Finite.py'),
                        '--extra-owner','--max-width',str(finite['max_width']),'--compare',str(path)],check=True,stdout=subprocess.DEVNULL)
    old={tuple(x) for x in finite['kernel']['residual']}
    rejected={tuple(x) for x in finite['kernel']['exclusions']}
    assert len(old)==127 and len(rejected)==23 and not old&rejected and old|rejected==pool.keys()
    current={k:pool[k] for k in old}
    z={'prior':len(current),'without_parity':project(current,parity=False),'with_parity':project(current)}
    base,par=z['without_parity'],z['with_parity']
    assert (base['remaining'],par['remaining'],par['strict_shrinks'])==(31,30,26)
    assert par['sizes']==[685,0,179]
    assert par['parity']==[10001,1,10001] and par['named_coordinates']==0
    assert set(cols(par))<=set(cols(base))<=set(current)
    if args.check:assert z==json.loads((C/'Exterior48ReserveReceipt.json').read_bytes())
    if not args.windows:
        for key in ('without_parity','with_parity'):z[key].pop('windows')
    print(json.dumps(z,indent=2))

if __name__=='__main__':main()
