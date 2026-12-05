"""Exact local owner height exclusions, independent of a price-envelope success."""
from R6FourPrices import P, E, FACTORS, mandatory_five, prod, json
from math import gcd

def check():
    assert __debug__;par=E.scope_data();assert par['scope']==[18,1] and 18 in par['v3_open'];bans=par['conditional_bans'];assert bans==[7,11,13,31,43]
    ax,=mandatory_five((18,));assert ax['tail']==1370 and len(ax['open'])==174 and set((6,10,12))<=set(ax['open'])
    out=[]
    for e,q in ((6,19531),(10,12207031),(12,305175781)):
        f=P.F|{3:18,5:e};x,y,d=P.state(f); known=(1597,363889,4241,q);assert all(E.prime(k) and d%k==0 for k in known) and prod(FACTORS[18])==P.R.C.sigma(3,18) and q==P.R.C.sigma(5,e)
        rows=f|{p:2 for p in known};cut=[]
        # No assumption h<=24: this is a finite cut, not a complete axis.
        for p in known:
            for h in range(2,25,2):
                s=P.R.C.sigma(p,h); extra=[r for r in P.O.primes(2000) if r not in rows and s%r==0];assert all(E.prime(r) for r in extra)
                b=gcd(s,prod(bans));m=rows|{p:h}|{r:2 for r in extra};num=prod(P.R.C.sigma(r,u) for r,u in m.items());den=prod(r**u for r,u in m.items())
                if b>1 or num>2*den:cut.append([p,h,'ban' if b>1 else 'abundance',b if b>1 else extra])
        out.append(dict(v5=e,cuts=cut))
    return dict(scope=[18,1,3,18],rows=out)
if __name__=='__main__': print(json.dumps(check()),flush=True)
