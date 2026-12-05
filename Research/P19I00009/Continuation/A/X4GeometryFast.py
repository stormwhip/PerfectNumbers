"""Equivalent exact D2 geometry with cached per-receiver integer roots."""
from bisect import bisect_left,bisect_right
from itertools import product
from math import gcd,isqrt,lcm,prod
import D2 as D


def _reduce_square(a,d,m):
    """Return the reduced ratio a*m*m/d for coprime positive a,d."""
    # gcd(a,d)=1, so remove from d only the factors it shares with each
    # copy of m in turn; u*v = gcd(m*m,d), including repeated factors.
    u=gcd(m,d);v=gcd(m,d//u)
    return a*(m//u)*(m//v),d//(u*v)


def geometry(B,rows,ar,targets,named,blocks,eligible=None):
    V=D.V;crt,rectangle,square_count=D.crt,D.rectangle,D.square_count
    V.ROWS.clear();V.ROWS.update(rows);V.TARGETS=targets
    t=V.K.T; old,reg,small,high=t.ratio,t.O.owner_registry,t.small_rows,t.high
    X,d=ar.x,ar.d
    other_cap=max(B//(X*(d//Z)) for _,Z in blocks)
    def actual_ratio(p,e,ts,gs,rows,out):
        if p not in named:
            c=V.R.C.valuation(d,p)
            if e<c or X*(d//p**c)*p**e>B:return None
        return V.K.admissible_ratio(p,e,ts,gs,rows,out)
    t.ratio,t.O.owner_registry=actual_ratio,D.registry
    t.small_rows=lambda ts,gs,e,C:D.small_rows(t,ts,gs,e,min(C,other_cap),eligible)
    t.high=lambda p,g,C,k,eu:high(p,g,min(C,other_cap),k,eu)
    try:
        data=t.cost(rows,targets,hints=tuple(named),details=True)
        if data is None:raise NotImplementedError('ordinary owner vacancy needs a separate Euler-role check')
        raw,refund,owners,_,gs=data
        cols,lows=V.column_data(owners,ar.x,ar.sigma,ar.d,V.K.admissible_ratio)
    finally:t.ratio,t.O.owner_registry,t.small_rows,t.high=old,reg,small,high
    assert set(owners)==set(named)
    rn,rd=raw.numerator,raw.denominator;assert raw>refund*B
    E=prod(lows.values());ext=B//(X*d*E);rough=[];squares=[isqrt(Z)**2==Z for _,Z in blocks]
    for (k,Z),sq in zip(blocks,squares):
        R=next((r for r in range(2*k+1,100001,2*k) if Z%r==0),100001)
        rough.append(1 if sq else R)
    P=prod(rough);bounds=[B//(X*d*E*P),*(B//(X*(d//Z)*E*(P//r)) for (_,Z),r in zip(blocks,rough))]
    columns=[]
    for p,items in cols.items():
        for u,extra,Z,val in items:
            max_q=B//(X*d*(E//lows[p])*extra);r=owners[p]/val
            if max_q>=5:columns.append((u,max_q,Z,r.numerator,r.denominator))
    columns.sort(key=lambda col:col[1],reverse=True)
    vectors=[(prod(p**i for p,i in zip(targets,ix)),ix) for ix in product(*(range(g+1) for g in gs))];vectors.sort();masses=[M for M,_ in vectors]
    valid=[not sq and X*d*E*(P//r)<=B for sq,r in zip(squares,rough)];assert all(gcd(Z,m)==1 for _,Z in blocks for m in targets)
    ans={'gaps':list(gs),'raw_floor':len(str(int(raw)))-1,'nonlin_floor':len(str(int(raw/refund)))-1,
         'owners':len(owners),'interior':[],'exterior':[],'merged':[{} for _ in blocks],
         'geometry_order_pairs':[{} for _ in blocks],'fresh_order_pairs':{},
         'counts':dict(interior_block=[0]*len(blocks),ordinary_placement=[0]*len(bounds),named_placement=0,coordinates=0,direct_products=0)}
    ct=ans['counts'];largest=max(bounds);roots={};R2=2*rn
    pr3=3*B*rd;gd=gcd(pr3,R2);pr3//=gd;dr2=R2//gd
    for M,ix in vectors:
        lo=max(5,2*M-1);M2=B*M*M*rd;hi=M2//rn
        if lo>hi:continue
        ct['coordinates']+=1
        for j,(k,Z) in enumerate(blocks):
            if not valid[j]:continue
            A=lcm(4,2*k); m=lcm(M,A); u=crt(-1,M,1,A);c=crt(-Z,M,Z,A)
            if u is None or c is None:continue
            box=rectangle(Z,m,u,c,lo,min(hi,Z))
            if box is None:continue
            a,b,c,w=box; nn,hh=(b-a)//m+1,(w-c)//m+1
            if not square_count(Z,a,c,m,nn,hh):continue
            if min(nn,hh)<=512:
                cand=range(a,b+1,m) if nn<=hh else (Z//v for v in range(c,w+1,m) if Z%v==0)
                ct['direct_products']+=min(nn,hh)
                if not any(a<=q<=b and Z%q==0 and Z%(q*q) for q in cand):continue
            ct['interior_block'][j]+=1;ans['interior'].append([j,list(ix),*box,m])
        high=min(hi,ext)
        if lo>high:continue
        named_max=0;room=tuple(g-i for i,g in zip(ix,gs))
        for w,qhi,Z,n,d0 in columns:
            threshold=max(lo,named_max+1)
            if qhi<threshold:break
            if Z<threshold or M2*n<threshold*rn*d0 or any(i>g for i,g in zip(w,room)):continue
            q=min(qhi,M2*n//(rn*d0),Z//((-Z)%M or M))
            if q>=lo:named_max=max(named_max,q)
        ct['named_placement']+=named_max>=lo
        P3=3*M2;L2=lo*lo
        # Reduce the fixed ratio 3*B*rd/R2 once; the helper supplies exactly
        # the same reduced (P3,R2) as the old gcd(3*B*M*M*rd,2*rn) per M.
        Hmin=(L2*R2+P3-1)//P3;Hmax=(3*largest-1)//(2*L2);limits=[0]*len(bounds)
        P3,den=_reduce_square(pr3,dr2,M)
        a0,b0=bisect_left(masses,Hmin),bisect_right(masses,Hmax)
        if prod(j+1 for j in room)<b0-a0:
            subset=[]
            for w in product(*(range(j+1) for j in room)):
                H=prod(p**j for p,j in zip(targets,w))
                if Hmin<=H<=Hmax:subset.append((H,w))
            subset.sort()
        else:subset=((H,w) for H,w in vectors[a0:b0] if all(i<=j for i,j in zip(w,room)))
        for H,w in subset:
            if H not in roots:roots[H]=tuple(isqrt((3*U-1)//(2*H)) for U in bounds)
            highs=roots[H];cap=min(high,isqrt(P3*H//den))
            for i,h0 in enumerate(highs):
                if h0<lo:continue
                h=min(cap,h0);assert h>=lo;limits[i]=max(h,limits[i]);ct['ordinary_placement'][i]+=1
                if i:
                    tab=ans['merged'][i-1];tab[w]=min(lo,tab.get(w,lo));ans['geometry_order_pairs'][i-1].setdefault(w,[]).append((M,lo,h))
                else:ans['fresh_order_pairs'].setdefault(w,[]).append((M,lo,h))
        qhi=min(high,max(named_max,*limits)); a=max(1,(lo+2*M)//(2*M)); b=(qhi+1)//(2*M)
        a+=a%2==0;b-=b%2==0
        if a<=b:ans['exterior'].append([list(ix),a,b,named_max>=lo,*[h>=lo for h in limits]])
    return ans,bounds
