"""Tighten four-price proof by exact cap for T return; reuse mandatory named DP."""
from R6FourPrices import P,E,FACTORS,mandatory_five,tighten,guard,census,Fraction,cache,prod,json,argparse

def check(es,L,K):
    assert __debug__;E.FACTORS[18]=FACTORS[18];axis,=mandatory_five((18,));assert axis['scope']==[18,1,18] and axis['owner']==5 and axis['tail']==1370 and len(axis['open'])==174 and set(es)<=set(axis['open']);stats={}
    def combine(P,fixed,bans,L,X,D,U,parity,gaps,J,A,ps,named):
        H,C=gaps[19],gaps[5]; cap=P.B//X
        data=tighten(P,fixed,D,parity,parity,U,bans,(p for p in ps if p<L));assert data is not None
        bans,mins,_=data;ok=guard(P,fixed,mins,bans,ps)
        bs,ct=census(cap,J,H,A,C,L,K,D,U);stats[fixed[5]]=dict(bases=len(bs),terms=ct)
        prices=(P.T,19,L,K);caps=(J,H,A,C)
        @cache
        def den(v):return prod(k**(4*t) for k,t in zip(prices,v))
        # Relax additive charge/caps in 19,3. Track T,5 jointly across bases.
        dp={}
        qi=tuple(gaps).index(19)+2;ci=tuple(gaps).index(5)+2
        for v,w in named.items():
            key=(v[0],v[ci]);z=w/Fraction(19**(4*v[qi])*K**(4*v[ci]));dp[key]=min(dp.get(key,z),z)
        for p in sorted(bs-fixed.keys()-mins.keys()-set(bans)):
            u=2;w=p*p;lim=U if D%p else cap;d=p-1;col={}
            while w<=lim:
                j=P.return_t(p,u);a=P.return_3(p,u);b=P.val(u+1,19) if p%19==1 else 0
                if p%19!=1 and pow(p,u+1,19)==1:b=P.val(P.R.C.sigma(p,u),19)
                c=P.val(u+1,5) if p%5==1 else 0;v=(j,b,a,c);key=(j,c)
                if all(i<=g for i,g in zip(v,caps)) and w*w<den(v) and all(pow(p,u+1,q*d)!=1 for q in bans) and all(pow(p,u+1,q**(t+1)*d)!=1 for q,t in gaps.items()) and ok(p,u):
                    z=Fraction(w*w,den(v));col[key]=min(col.get(key,z),z)
                u+=2;w*=p*p
            if col:
                new=dp.copy()
                for (i,k),v in dp.items():
                    for (j,c),w in col.items():
                        key=i+j,k+c
                        if key[0]<=J and key[1]<=C:
                            z=w*v;new[key]=min(new.get(key,z),z)
                dp=new
        return min(dp.values())*19**(4*H)*K**(4*C)
    out=E.run(18,es,cutoff=L,combine=combine);return dict(out,stats=stats,K=K)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('es',type=int,nargs='*',default=[6,10,12]);p.add_argument('--L',type=int,default=151);p.add_argument('--K',type=int,default=4096);a=p.parse_args();print(json.dumps(check(a.es,a.L,a.K)),flush=True)
