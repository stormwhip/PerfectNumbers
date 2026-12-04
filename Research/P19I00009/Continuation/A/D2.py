"""Compute scope-bound exact projection on the remaining x12/D2 seed."""
import argparse
from bisect import bisect_left,bisect_right
from hashlib import sha256
from itertools import product
import json
from math import gcd,isqrt,lcm,prod
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from Terminals import H,registry,terminal,sigma,split
from D2Split import OWNER,FACTORS
from PriceSpeed import small_rows
sys.path.insert(0,str(H/'D'))
import ExteriorH6 as V
sys.path.insert(0,str(H/'G'))
from X36Interior import crt,rectangle,square_count


def geometry(B,rows,ar,targets,named,blocks,eligible=None):
    V.ROWS.clear();V.ROWS.update(rows);V.TARGETS=targets
    t=V.K.T; old,reg,small,high=t.ratio,t.O.owner_registry,t.small_rows,t.high
    X,D=ar.x,ar.d
    other_cap=max(B//(X*(D//Z)) for _,Z in blocks)
    def actual_ratio(p,e,ts,gs,rows,out):
        if p not in named:
            c=V.R.C.valuation(D,p)
            if e<c or X*(D//p**c)*p**e>B:return None
        return V.K.admissible_ratio(p,e,ts,gs,rows,out)
    t.ratio,t.O.owner_registry=actual_ratio,registry
    t.small_rows=lambda ts,gs,e,C:small_rows(t,ts,gs,e,min(C,other_cap),eligible)
    t.high=lambda p,g,C,d,eu:high(p,g,min(C,other_cap),d,eu)
    try:
        data=t.cost(rows,targets,hints=tuple(named),details=True)
        if data is None:raise NotImplementedError('ordinary owner vacancy needs a separate Euler-role check')
        raw,refund,owners,_,gs=data
        cols,lows=V.column_data(owners,ar.x,ar.sigma,ar.d,V.K.admissible_ratio)
    finally:t.ratio,t.O.owner_registry,t.small_rows,t.high=old,reg,small,high
    assert set(owners)==set(named)
    rn,rd=raw.numerator,raw.denominator
    # For the all-ordinary preload. These may only be charged after excluding
    # all named Euler roles through the worst exact named/nonlinear refund.
    assert raw>refund*B
    X,D=ar.x,ar.d; E=prod(lows.values()); ext=B//(X*D*E)
    rough=[]
    for k,Z in blocks:
        R=next((r for r in range(2*k+1,100001,2*k) if Z%r==0),100001)
        rough.append(1 if isqrt(Z)**2==Z else R)
    P=prod(rough)
    bounds=[B//(X*D*E*P),*(B//(X*(D//Z)*E*(P//r)) for (_,Z),r in zip(blocks,rough))]
    columns=[]
    for p,items in cols.items():
        for u,extra,Z,val in items:
            max_q=B//(X*D*(E//lows[p])*extra)
            r=owners[p]/val
            if max_q>=5:columns.append((u,max_q,Z,r.numerator,r.denominator))
    vectors=[(prod(p**i for p,i in zip(targets,ix)),ix) for ix in product(*(range(g+1) for g in gs))]
    vectors.sort(); masses=[M for M,_ in vectors]
    columns.sort(key=lambda col:col[1],reverse=True)
    assert all(gcd(Z,m)==1 for _,Z in blocks for m in targets)
    ans={'gaps':list(gs),'raw_floor':len(str(int(raw)))-1,'nonlin_floor':len(str(int(raw/refund)))-1,
         'owners':len(owners),'interior':[],'exterior':[],'merged':[{} for _ in blocks],
         'geometry_order_pairs':[{} for _ in blocks],'fresh_order_pairs':{},
         'counts':dict(interior_block=[0]*len(blocks),ordinary_placement=[0]*len(bounds),
                       named_placement=0,coordinates=0,direct_products=0)}
    ct=ans['counts']
    for M,ix in vectors:
        lo=max(5,2*M-1); hi=B*M*M*rd//rn
        if lo>hi:continue
        ct['coordinates']+=1
        for j,((k,Z),r) in enumerate(zip(blocks,rough)):
            if isqrt(Z)**2==Z or X*D*E*(P//r)>B: continue
            A=lcm(4,2*k); m=lcm(M,A); u=crt(-1,M,1,A);c=crt(-Z,M,Z,A)
            if u is None or c is None:continue
            box=rectangle(Z,m,u,c,lo,min(hi,Z))
            if box is None:continue
            a,b,c,d=box; n,h=(b-a)//m+1,(d-c)//m+1
            if not square_count(Z,a,c,m,n,h):continue
            if min(n,h)<=512:
                cand=range(a,b+1,m) if n<=h else (Z//v for v in range(c,d+1,m) if Z%v==0)
                ct['direct_products']+=min(n,h)
                if not any(a<=q<=b and Z%q==0 and Z%(q*q) for q in cand):continue
            ct['interior_block'][j]+=1;ans['interior'].append([j,list(ix),*box,m])
        high=min(hi,ext)
        if lo>high:continue
        named_max=0
        room=tuple(g-i for i,g in zip(ix,gs)); M2=B*M*M*rd
        for w,qhi,Z,n,d in columns:
            threshold=max(lo,named_max+1)
            if qhi<threshold:break
            if Z<threshold or M2*n<threshold*rn*d or any(i>g for i,g in zip(w,room)):continue
            q=min(qhi,M2*n//(rn*d),Z//((-Z)%M or M))
            if q>=lo:named_max=max(named_max,q)
        ct['named_placement']+=named_max>=lo
        Hmin=(2*lo*lo*rn+3*B*M*M*rd-1)//(3*B*M*M*rd)
        Hmax=(3*max(bounds)-1)//(2*lo*lo)
        limits=[0]*len(bounds)
        for H,w in vectors[bisect_left(masses,Hmin):bisect_right(masses,Hmax)]:
            if any(i+j>g for i,j,g in zip(ix,w,gs)):continue
            for t,U in enumerate(bounds):
                if 2*lo*lo*H>=3*U:continue
                h=min(high,isqrt(min((3*U-1)//(2*H),3*B*M*M*H*rd//(2*rn))))
                assert h>=lo
                limits[t]=max(h,limits[t]);ct['ordinary_placement'][t]+=1
                if t:
                    tab=ans['merged'][t-1];tab[w]=min(lo,tab.get(w,lo))
                    ans['geometry_order_pairs'][t-1].setdefault(w,[]).append((M,lo,h))
                else:ans['fresh_order_pairs'].setdefault(w,[]).append((M,lo,h))
        qhi=min(high,max(named_max,*limits)); a=max(1,(lo+2*M)//(2*M)); b=(qhi+1)//(2*M)
        a+=a%2==0;b-=b%2==0
        if a<=b:ans['exterior'].append([list(ix),a,b,named_max>=lo,*[h>=lo for h in limits]])
    return ans,bounds


def square_data():
    text,B,st,ar,named,blocks=terminal(2)
    e,st,ar=next(row for row in split(B,st,ar,OWNER) if row[0]==2);assert e==2
    reg=registry(); assert prod(FACTORS[e])==sigma(OWNER,e) and all(reg(p) for p in FACTORS[e])
    named={p:V.R.C.valuation(ar.d,p) for p in named.keys()|set(FACTORS[e])|set(V.K.T.O.primes(3000)) if ar.d%p==0}
    U=ar.d//prod(p**c for p,c in named.items())
    assert prod(W for _,W in blocks)==U
    return text+f'exact {OWNER} 2\n',B,st,ar,named,blocks


def compute(square=False):
    return projection(square_data() if square else terminal(2), [2,6,2,719850697,12,2,2]+([OWNER,2] if square else []))


def projection(data,scope):
    assert __debug__
    text,B,st,ar,named,blocks=data
    targets=tuple(p for p,e in st.exact if p>(B//ar.x).bit_length()+1 and ar.sigma%p**e)
    ans,_=geometry(B,dict(st.exact),ar,targets,named,blocks)
    merged=ans.pop('merged');ans.pop('geometry_order_pairs');ans.pop('fresh_order_pairs')
    ans.update(scope=scope,seed_sha256=sha256(text.encode('ascii')).hexdigest(),
               interior_count=len(ans['interior']),exterior_count=len(ans['exterior']),
               merged_counts=list(map(len,merged)),closed=not ans['interior'] and not ans['exterior'])
    return ans

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--windows',action='store_true');p.add_argument('--check',action='store_true')
    p.add_argument('--square',action='store_true',help='price only the last forced v_R=2 subcell')
    p.add_argument('--x26',action='store_true',help='price only the last anchor-2/x26 owner-height subcell')
    p.add_argument('--x24',type=int,choices=(2,6),help='price one surviving anchor-2/x24 owner-height subcell')
    opt=p.parse_args();assert not (opt.windows and opt.check) and sum(map(bool,(opt.square,opt.x26,opt.x24)))<=1
    if opt.x26:
        from Scout import OWNERS,last26
        ans=projection(last26(),[2,6,2,719850697,26,OWNERS[26],4])
    elif opt.x24:
        from Scout import OWNERS,x24_data
        ans=projection(x24_data(opt.x24),[2,6,2,719850697,24,OWNERS[24],opt.x24])
    else:
        ans=compute(opt.square)
    if not opt.windows:
        for k in ('interior','exterior'):
            ans[k+'_sha256']=sha256(json.dumps(ans.pop(k),separators=(',',':')).encode()).hexdigest()
    if opt.check:
        if opt.x24:
            assert opt.x24==2
            name='X24SquareReceipt.json'
        else:
            name='D2SquareReceipt.json' if opt.square else 'X26LastReceipt.json' if opt.x26 else 'D2Receipt.json'
        assert ans==json.loads(Path(__file__).with_name(name).read_bytes())
    print(json.dumps(ans,sort_keys=True))

if __name__=='__main__':main()
