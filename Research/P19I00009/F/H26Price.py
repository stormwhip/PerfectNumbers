"""No-ban named pricing and exact Euler projection for f12/h26."""
from fractions import Fraction
from hashlib import sha256
import gzip
from functools import cache
from itertools import product
from math import gcd, isqrt, prod
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H26Factors import BLOCKS, ROWS, S, T, check as check_factors
from Check import BASE, R19, sig, state, vp


def strip(n,bs):return n//prod(p**vp(n,p) for p in bs)
def floor(n):return len(str(int(n)))-1


def interior(Z,M,low,high,limit=50000):
    if low>high:return ('empty',0)
    assert Z%13 and gcd(52,M)==1
    def crt(a,b,m):return (a+M*((b-a)*pow(M,-1,m)%m))%(M*m)
    qm,cm=52*M,26*M
    qr=crt(-1,1,52);cr=crt(-Z,1,26)
    lo=(Z+high-1)//high;hi=Z//low
    q0=low+(qr-low)%qm;c0=lo+(cr-lo)%cm
    nq=max(0,(high-q0)//qm+1);nc=max(0,(hi-c0)//cm+1);n=min(nq,nc)
    if n>limit:return ('long',str(n))
    vals=range(q0,high+1,qm) if nq<=nc else (Z//c for c in range(c0,hi+1,cm) if Z%c==0)
    keep=[str(q) for q in vals if low<=q<=high and q%qm==qr and Z%q==0 and pow(2,q-1,q)==1]
    return ('candidates',keep,n) if keep else ('empty',n)


def qwindow(M,high):
    n=(high+1)//(2*M)
    return n-(n+1)%2


def check():
    assert __debug__
    check_factors()
    sys.path.insert(0,str(R19/'LeadCells'))
    import ManyTargets as MT
    from OwnerReserve import owner_registry
    from BigPrime import PrimeRegistry
    original=owner_registry()
    pool=json.loads((HERE/'H26Registry.json').read_bytes())['ecpp']; chain=PrimeRegistry(pool)
    @cache
    def reg(p):return chain(p) if str(p) in pool else original(p)
    MT.O.owner_registry=lambda:reg
    X,out,D=state(ROWS); cap=BASE//X; ext=cap//D
    hs=tuple(sorted({854308671269,17970716453,*(p for seq in BLOCKS.values() for p in seq)}))
    assert all(reg(p) for p in (*ROWS,*hs)) and all(D%p==0 for p in hs)
    ts=T,S; g,k=[ROWS[p]-vp(out,p) for p in ts]
    assert min(ts)>cap.bit_length()+1 and not any(e%2 for e in ROWS.values())
    raw,worst,costs,ordinary_loss,gaps=MT.cost(ROWS,ts,hints=hs,details=True)
    assert gaps==[11,25] and set(hs)<=costs.keys()
    assert raw>0
    cut=raw/BASE
    bank=ROWS.keys()|costs.keys()
    Z=strip(sig(T,12),bank)
    assert Z>1 and Z%13 and strip(sig(S,26),bank)==1 and Z==strip(D,costs)
    parity=1 if isqrt(Z)**2==Z else next((p for p in range(27,10001,26) if vp(Z,p)%2),10001)
    records={}; topup={}
    for p,price in costs.items():
        c=vp(D,p); cols=[]
        for a in range(c+c%2,cap.bit_length()+1,2):
            xp=p**(a-c)
            if xp>ext:break
            z=sig(p,a)
            r=MT.ratio(p,a,ts,gaps,ROWS,out)
            if r is not None:cols.append((vp(z,T),vp(z,S),xp,r,z))
        assert cols and min(c[3] for c in cols)==price
        records[p]=cols; topup[p]=min(c[2] for c in cols)
    paid=prod(topup.values());free=BASE//(X*D*paid*parity); block=BASE//(X*(D//Z)*paid)
    t,s=([p**a for a in range(c+1)] for p,c in zip(ts,gaps))
    irem=[]; idiv=0; ibase=0; exterior={}; roles={'named':0,'free':0,'block':0}; nsh={'free':0,'block':0,'r_less_H':0}; named_shapes=0
    # Each (j,v) stores the union upper endpoint across all possible ordinary emitter roles.
    for j,v in product(range(g+1),range(k+1)):
        M=t[j]*s[v]; q0=max(5,2*M-1); solo=int(M*M/cut)
        if q0>solo:continue
        if q0<=Z and q0*((-Z)%M or M)<=Z:
            ibase+=1; d=interior(Z,M,q0,min(solo,Z))
            if d[0]!='long':idiv+=d[-1]
            if d[0]!='empty':irem.append([j,v,*d])
        # Named emitter: all unnamed rows are ordinary; charge the entire Z
        # with its top-up, and the exact prepaid ordinary owner increment once.
        best={}
        for p,cols in records.items():
            for a,b,x,price,z in cols:
                if a+j>g or b+v>k:continue
                upper=min(solo,int(M*M*costs[p]/(cut*price)),z//((-z)%M or M),
                          BASE//(X*D*parity*(paid//topup[p])*x))
                if upper<q0:continue
                named_shapes+=1; best['named']=max(best.get('named',0),qwindow(M,upper))
        lower=Fraction(2*q0*q0)*cut/(3*M*M)
        for label,cash in [('free',free),('block',block)]:
            gmax=min(ext//paid if label=='block' else free,solo)
            if gmax<q0:continue
            lim=(3*cash-1)//(2*q0*q0)
            if lim<lower:continue
            for a,b in product(range(g-j+1),range(k-v+1)):
                H=t[a]*s[b]
                if not lower<=H<=lim:continue
                upper=min(gmax,isqrt(min((3*cash-1)//(2*H),int(3*M*M*H/(2*cut)))))
                m=qwindow(M,upper)
                if m<1:continue
                nsh[label]+=1;best[label]=max(best.get(label,0),m)
                if label=='block' and 2*q0*H>3*Z and 0<block//(q0*Z)<H:nsh['r_less_H']+=1
        for label,m in best.items():
            if m>=1:roles[label]+=1
        if best:exterior[j,v]=best
    rejected=[]; scanned=0; short_survivors=[]
    for (j,v),best in exterior.items():
        top=max(best.values())
        if top>4095:continue
        possible=[]
        for n in range(1,top+1,2):
            if n%T==0 or n%S==0:continue
            q=2*t[j]*s[v]*n-1; scanned+=1
            if all(q==p or pow(p,q-1,q)==1 for p in (2,3,5,7,11,13,17,19,23,29,31,37,41)):possible.append(n)
        if possible:short_survivors.append([j,v,possible])
        else:rejected.append([j,v])
    high=raw/worst
    return {'scope':[12,26], 'closed':False,'owners':sorted(map(str,costs)), 'gaps':[g,k],
            'raw_floor10':floor(raw),'named_or_nonlinear_floor10':floor(high),'named_or_nonlinear_closed':high>BASE,
            'anonymous_block_floor10':floor(Z),'block_parity':parity,'budget_floors':[floor(free),floor(block)],
            'internal_coarse':ibase,'internal_exact_divisions':idiv,'internal_remaining':irem,
            'exterior_coords_by_role':roles,'exterior_shapes':{**nsh,'named':named_shapes},
            'exterior_coords':len(exterior),'short_tested':scanned,'short_excluded':rejected,'short_survivors':short_survivors,
            'exterior_remaining':[[j,v,{k:str(n) for k,n in best.items()}] for (j,v),best in exterior.items() if [j,v] not in rejected]}


if __name__=='__main__':
    result=check()
    if '--check' in sys.argv:
        old=gzip.decompress((HERE/'H26PriceReceipt.json.gz').read_bytes())
        assert sha256(old).hexdigest()=='d50e2fbd56b5de9cf266eca76ebce3077e5e7badf8f35df39a6ece39c2bb6768'
        assert json.loads(old)==result
    print(json.dumps(result,indent=2))
