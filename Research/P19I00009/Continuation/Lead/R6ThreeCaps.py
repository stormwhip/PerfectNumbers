"""Four-target lower price with additive caps on T,3,5; keep integer numerators."""
from R6Replay import V,W,root,power
from R6FourPrices import P,E,FACTORS,mandatory_five,tighten,guard,census,Fraction,cache,prod,json,argparse

def check(es,L,K,penalties=(),split_owner=None,minimum=2,exact=None,extra=(),nested=()):
    assert __debug__;E.FACTORS[18]=FACTORS[18];axis,=mandatory_five((18,));assert axis['scope']==[18,1,18] and axis['owner']==5 and axis['tail']==1370 and len(axis['open'])==174 and set(es)<=set(axis['open']);stats={}
    def combine(P,fixed,bans,L,X,D,U,parity,gaps,J,A,ps,named):
        H,C=gaps[19],gaps[5]; cap=P.B//X
        data=tighten(P,fixed,D,parity,parity,U,bans,(p for p in ps if p<L));assert data is not None
        bans,mins,_=data
        if split_owner is not None:
            assert split_owner in mins and minimum>=2 and minimum%2==0 and (exact is None or exact==minimum)
            mins[split_owner]=max(mins[split_owner],minimum)
        if extra:
            assert exact is not None and all(E.prime(r) and P.R.C.sigma(split_owner,exact)%r==0 and D%r and r not in fixed and r not in bans for r in extra)
            mins.update({r:2 for r in extra})
        exacts={split_owner:exact} if exact is not None else {}
        for q,u,v,qs in nested:
            assert q in mins and q not in exacts and u>=2 and u%2==0 and (v is None or v==u)
            mins[q]=max(mins[q],u)
            if v is not None:exacts[q]=v
            for r in qs:
                assert v is not None and E.prime(r) and P.R.C.sigma(q,v)%r==0 and D%r and r not in fixed and r not in bans
                mins[r]=max(mins.get(r,2),2)
        ok=guard(P,fixed,mins,bans,ps)
        bs,ct=census(cap,J,H,A,C,L,K,D,U);stats[fixed[5]]=dict(bases=len(bs),terms=ct)
        @cache
        def den(j,a,c):return (P.T**j*L**a*K**c)**4
        # Track T,3,5 and retain the rational mass already divided by 19^(4b).
        # Cap on 19 may be omitted when combining bases (optimistic relaxation).
        dp={}; qi=tuple(gaps).index(19)+2;ci=tuple(gaps).index(5)+2
        # Rebuild compulsory rows with output-induced abundance: unlike the
        # optional guard, p is already in mass at its minimum and must NOT be
        # counted twice. Force every fresh small divisor simultaneously.
        ar=fixed|mins;sig=P.R.C.sigma; mass=prod(Fraction(sig(q,t),q**t) for q,t in ar.items());fresh=[q for q in ps if 2<q<3000 and q not in ar and q not in bans];dp={(0,0,0):Fraction(1)}
        for p in mins:
            u=mins[p];w=p**u;lim=U*p**parity.get(p,0);d=p-1;col={};other=mass/Fraction(sig(p,u),w)
            while w<=lim:
                if p in exacts and u!=exacts[p]:break
                z=sig(p,u);v=P.return_t(p,u),P.return_3(p,u),P.val(z,5);b=P.val(z,19)
                if v[0]<=J and v[1]<=A and v[2]<=C and b<=H and all(z%q for q in bans) and all(z%q**(g+1) for q,g in gaps.items()):
                    ab=other*Fraction(z,w)*prod(Fraction(q*q+q+1,q*q) for q in fresh if z%q==0)
                    if ab<=2:
                        val=Fraction(w*w,19**(4*b));col[v]=min(col.get(v,val),val)
                u+=2;w*=p*p
            new={}
            for (i,t,k),v in dp.items():
                for (j,a,c),w in col.items():
                    key=i+j,t+a,k+c
                    if key[0]<=J and key[1]<=A and key[2]<=C:
                        z=w*v;new[key]=min(new.get(key,z),z)
            dp=new
        assert dp
        start=dp; cols=[]
        for p in sorted(bs-fixed.keys()-mins.keys()-set(bans)):
            u=2;w=p*p;lim=U if D%p else cap;d=p-1;col={}
            while w<=lim:
                j=P.return_t(p,u);a=P.return_3(p,u);b=P.val(u+1,19) if p%19==1 else 0
                if p%19!=1 and power(p,u+1,19)==1:b=P.val(P.R.C.sigma(p,u),19)
                c=P.val(u+1,5) if p%5==1 else 0;key=j,a,c
                if j<=J and b<=H and a<=A and c<=C and w*w<den(*key)*19**(4*b) and all(power(p,u+1,q*d)!=1 for q in bans) and all(power(p,u+1,q**(t+1)*d)!=1 for q,t in gaps.items()) and ok(p,u):
                    z=Fraction(w*w,19**(4*b));col[key]=min(col.get(key,z),z)
                u+=2;w*=p*p
            if col:cols.append((p,col))
        from H1AbundanceBudget import costs
        scale=10**10;budget,charge=costs(P,fixed,mins,scale);answer=Fraction(0)
        for penalty in penalties or [0]:
            # Sum floor(scale/p)<=budget, so multiplying the normalized cost of
            # each selected row by 2^floor(penalty*charge/scale) costs at most
            # the global factor 2^floor(penalty*budget/scale).
            dp=start
            for p,rawcol in cols:
                penalty_factor=1<<(penalty*charge(p)//scale)
                col={k:v*penalty_factor for k,v in rawcol.items() if v*penalty_factor<den(*k)}
                if not col:continue
                new=dp.copy()
                for (i,t,k),v in dp.items():
                    for (j,a,c),w in col.items():
                        key=i+j,t+a,k+c
                        if key[0]<=J and key[1]<=A and key[2]<=C:
                            z=w*v;new[key]=min(new.get(key,z),z)
                dp=new
            bound=min(z/den(*k) for k,z in dp.items())*19**(4*H)*K**(4*C)/(1<<(penalty*budget//scale));answer=max(answer,bound)
        f=answer*X**2*(P.T**J*L**A)**4;stats[fixed[5]]['floor']=(len(str(f.numerator//f.denominator))-1)//2
        print(json.dumps(dict(v5=fixed[5],**stats[fixed[5]])),flush=True)
        return answer
    out=E.run(18,es,cutoff=L,combine=combine);return dict(out,stats=stats,K=K)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('es',type=int,nargs='*',default=[6,10,12]);p.add_argument('--L',type=int,default=701);p.add_argument('--K',type=int,default=65536);p.add_argument('--penalties',type=int,nargs='+');a=p.parse_args();print(json.dumps(check(a.es,a.L,a.K,a.penalties)),flush=True)
