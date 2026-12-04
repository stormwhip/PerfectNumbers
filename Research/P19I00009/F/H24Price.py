"""Exact factor, mandatory spectrum, and bounded pricing packet for f12/h24 only."""
from fractions import Fraction
from functools import cache
from itertools import product
from math import gcd,isqrt,prod
from pathlib import Path
import gzip
import json
import sys

H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from Check import BASE,R19,T,sig,state,vp
from H26Price import interior,strip

S=130027
L=4066565255627000056140703955834612214344106601653283450408593709217466094871365974971235530951
Z5=(41,661,10547564603406781)
Z25=(1201,390751,L)
R0={19:30,T:12,S:24}
P,Q=854308671269,17970716453
HINTS=(*Z5,*Z25,P,Q)


def floor(x): return len(str(int(x)))-1


def ratio(MT,rows,ts,hints):
    X,out,D=MT.state(rows); cap=BASE//X; y=MT.cost(rows,ts,hints=hints,details=True)
    raw,worst,names,loss,gaps=y
    columns={}; mins={}; eligible={}
    for p in names:
        c=vp(D,p); ordinary=[]; odd=[]
        for a in range(c,cap.bit_length()+1):
            pay=p**(a-c)
            if pay>cap//D:break
            if a%2 and (p%4!=1 or a%4!=1):continue
            z=sig(p,a); r=MT.ratio(p,a,ts,gaps,rows,out)
            if r is not None:
                (odd if a%2 else ordinary).append((vp(z,T),vp(z,S),pay,r,z,a))
        assert ordinary and min(col[3] for col in ordinary)==names[p]
        columns[p]=ordinary; mins[p]=min(col[2] for col in ordinary); eligible[p]=odd
    return X,out,D,raw,worst,names,gaps,columns,mins,eligible


def check():
    assert __debug__
    sys.path.insert(0,str(R19/'LeadCells'))
    import ManyTargets as MT
    import ExactState as ES
    from OwnerReserve import owner_registry
    from BigPrime import PrimeRegistry
    frozen=owner_registry(); bundle=json.loads((H/'H24Registry.json').read_bytes())
    assert bundle['schema']=='V22ECPP1' and set(bundle['ecpp'])=={str(L)}
    proof=PrimeRegistry(bundle['ecpp'])
    @cache
    def reg(q):return proof(q) if q==L else frozen(q)
    MT.O.owner_registry=lambda:reg
    assert all(reg(r) for r in (*R0,*HINTS,13))
    assert prod(Z5)==sig(S,4) and prod(Z25)==sig(S,24)//sig(S,4)
    assert prod(Z5+Z25)==sig(S,24)
    old=json.loads((R19/'Receipt.jsonl').read_bytes().splitlines()[-1]); assert 24 in old['open_seconds']['12']
    X,out,D=state(R0); assert all(D%r==0 for r in HINTS) and vp(D,L)==1
    ext=BASE//(X*D)
    spectrum={str(p):ES.split(R0,p) for p in HINTS}
    ts=T,S; g,k=11,23
    assert [R0[p]-vp(out,p) for p in ts]==[g,k]
    X,out,D,raw,worst,names,gaps,cols,mins,eligible=ratio(MT,R0,ts,HINTS)
    assert gaps==[g,k]
    # Global nonlinear or any named Euler; separately calculate the named
    # rows' variants to identify which exact supports are still affordable.
    nonlinear_and_named=raw/worst
    named_small={str(p):[rec[-1] for rec in rs if raw*rec[3]<=BASE*names[p]]
                 for p,rs in eligible.items()}
    named_small={p:ls for p,ls in named_small.items() if ls}
    # Exact affordable mandatory L spectrum: price each L-height using only
    # the same verified owner roster (not discovery hints). Ordinary/nonlinear
    # bound and duplicate-capacity tests are recomputed for each new state.
    lifted={}
    for h in spectrum[str(L)]:
        rows=R0|{L:h}; data=MT.cost(rows,ts,hints=tuple(p for p in HINTS if p!=L),details=True)
        assert data is not None
        w,loss,_,_,gap=data
        lifted[str(h)]={'fixed_euler':bool(h%2),'gap':gap,'raw_floor10':floor(w),
                        'ordinary_or_nonlinear_floor10':floor(w/loss),
                        'whole_height_closed':bool(h%2 and w/loss>BASE)}
    Z=strip(sig(T,12),R0.keys()|names.keys())
    assert Z==strip(D,names) and Z%13 and strip(sig(S,24),R0.keys()|names.keys())==1
    parity=1 if isqrt(Z)**2==Z else next((p for p in range(27,10001,26) if vp(Z,p)%2),10001)
    paid=prod(mins.values()); free=BASE//(X*D*paid*parity); block=BASE//(X*(D//Z)*paid)
    counts={'internal_coarse':0,'internal_long':0,'internal_hits':0,'divisions':0,'exterior_named':0,
            'exterior_free':0,'exterior_block':0,'block_r_below_H':0}
    cutoff=raw/BASE; inside=[]; extrows=[]
    for j,v in product(range(g+1),range(k+1)):
        M=T**j*S**v; q0=max(5,2*M-1); solo=int(M*M/cutoff)
        if q0>solo:continue
        if q0<=Z and q0*((-Z)%M or M)<=Z:
            counts['internal_coarse']+=1
            a=interior(Z,M,q0,min(solo,Z),limit=2500)
            if a[0]=='long':counts['internal_long']+=1
            else:counts['divisions']+=a[-1];counts['internal_hits']+=a[0]=='candidates'
            if a[0]!='empty':inside.append([j,v,*a])
        hi={}
        for p,recs in cols.items():
            for a,b,x,price,z,_ in recs:
                if a+j>g or b+v>k:continue
                upper=min(solo,BASE//(X*D*parity*(paid//mins[p])*x),int(M*M*names[p]/(cutoff*price)),z//((-z)%M or M))
                if upper>=q0:hi['named']=max(hi.get('named',0),upper)
        lower=Fraction(2*q0*q0)*cutoff/(3*M*M)
        for label,cash in [('free',free),('block',block)]:
            qmax=min(solo,free if label=='free' else ext//paid)
            if qmax<q0:continue
            Hmax=(3*cash-1)//(2*q0*q0)
            if Hmax<lower:continue
            for i,u in product(range(g-j+1),range(k-v+1)):
                H0=T**i*S**u
                if not lower<=H0<=Hmax:continue
                upper=min(qmax,isqrt(min((3*cash-1)//(2*H0),int(3*M*M*H0/(2*cutoff)))))
                if upper<q0:continue
                if label=='block':counts['block_r_below_H']+=2*q0*H0>3*Z and 0<block//(q0*Z)<H0
                hi[label]=max(hi.get(label,0),upper)
        for label,x in hi.items():counts['exterior_'+label]+=1
        if hi:extrows.append([j,v,{label:str(((x+1)//(2*M))-(((x+1)//(2*M)+1)%2)) for label,x in hi.items()}])
    return {'scope':[12,24],'closed':False,'verified_secondary_factors':list(map(str,Z5+Z25)),
            'owners':list(map(str,sorted(names))),'floor10_X_D_XD':[floor(x) for x in (X,D,X*D)],
            'raw_floor10':floor(raw),'named_or_nonlinear_floor10':floor(nonlinear_and_named),'named_euler_heights':named_small,
            'mandatory_spectra':spectrum,'forced_large_owner_prices':lifted,'anonymous_block_floor10':floor(Z),
            'parity_topup':parity,'counts':counts,'internal_remaining':inside,'exterior_remaining':extrows}


if __name__=='__main__':
    result=check()
    if '--check' in sys.argv:
        assert result==json.loads(gzip.decompress((H/'H24PriceReceipt.json.gz').read_bytes()))
    print(json.dumps(result,separators=(',',':')))
