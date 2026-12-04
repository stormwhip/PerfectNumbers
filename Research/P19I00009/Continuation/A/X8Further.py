"""Exact fixed-Euler companion partitions, downstream of X8Upper."""
import argparse,json,sys
from math import gcd,prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Terminals import V
from X8Upper import (P,Q,OWNER,SQUARE,HINTS,problem,sigma,registry,T,FIXED,OUTPUT,
                     admissible_ratio,small_rows,discount_gate)

# A sparse Pocklington bank local to this new packet; frozen banks unchanged.
LARGE=9989225832588171146789185934393116483328489103987592459127396856328161388883
CERT={122762146127435800651:(92570332260631,),4867416396149206578024690611:(3036149521,11758402673),
      LARGE:(77470690950878465874495400524213339977109778846206763189088092757427071,),
      77470690950878465874495400524213339977109778846206763189088092757427071:(67837442037922335036137099633126377308158736798887903,),
      67837442037922335036137099633126377308158736798887903:(682921935532489632220059439,),
      682921935532489632220059439:(113820322588748272036676573,),
      113820322588748272036676573:(4851211,43569386681)}


def certify(p):
    if p not in CERT:return registry()(p)
    factors=CERT[p];F=prod(factors)
    assert (p-1)%F==0 and F*F>p and all(certify(q) for q in factors)
    return all(any(pow(x,p-1,p)==1 and gcd(pow(x,(p-1)//q,p)-1,p)==1 for x in range(2,64)) for q in factors)


def split(B,st,a,p):
    assert certify(p) and a.d%p==0 and p not in dict(st.exact)
    for child in V._split(st,a,p,B):
        c=V._arithmetic(child)
        if not c.conflict and c.x*c.d<=B and c.sigma<=2*c.x:
            yield dict(child.exact)[p],child,c


F={2:SQUARE,8:SQUARE+(37,109),10:(23,617,2267,2936401997,23893879671113,LARGE),
   12:(79,74959,33049383044263)}
NEXT={2:26243488801,8:26243488801,10:LARGE,12:33049383044263}
OUT={26243488801:{2:(3,919,18973,13166500689523),6:(29,17291,122762146127435800651,1090305833,4867416396149206578024690611),8:(3,3,919),10:(2069,)}}


def branch(h,e):
    r,_,B,st,a=problem(8);scope=[2,6,2,719850697,8,r,1,P,h,OWNER,e]
    _,st,a=next(v for v in split(B,st,a,r) if v[0]==1)
    assert st.euler and [(q,j) for q,j in st.exact if j%2]==[(r,1)]
    _,st,a=next(v for v in split(B,st,a,P) if v[0]==h)
    assert a.d%OWNER==0 and certify(OWNER)
    _,st,a=next(v for v in split(B,st,a,OWNER) if v[0]==e)
    f=HINTS[h];g=F[e]
    assert sigma(P,h)%prod(f)==0 and sigma(OWNER,e)%prod(g)==0 and all(certify(q) for q in f+g)
    bank=set(FIXED[8])|set(OUTPUT[8][1])|set(T.O.primes(3000))|set(f)|set(g)
    return scope,B,st,a,bank


def price(B,st,c,bank):
    assert st.euler
    n={q:T.R.C.valuation(c.d,q) for q in bank if c.d%q==0};assert all(certify(q) for q in n)
    D=c.d//prod(q**v for q,v in n.items());blocks=[gcd(D,sigma(r,k)) for r,k in st.exact]
    # Disjoint ordinary owners already require this common top-up. Record
    # complete single-owner minima, including branches that have none.
    ban={5}|({7} if c.sigma%27==0 else set())
    extra=1
    for q,v in sorted(n.items()):
        hs=[e for e,_,a in split(B,st,c,q) if all(a.sigma%r for r in ban)]
        if not hs:return dict(closed=True,no_ordinary_owner=True)
        assert hs[0]>=v and hs[0]%2==0
        extra*=q**(hs[0]-v)
    if c.x*c.d*extra>B:return dict(closed=True,floor=len(str(c.x*c.d*extra))-1)
    cap=B//(c.x*(c.d//max(blocks))*extra) if prod(blocks)==D and all(gcd(Z,W)==1 for i,Z in enumerate(blocks) for W in blocks[i+1:]) else B//(c.x*extra)
    rows=dict(st.exact);ts=tuple(r for r,k in st.exact if r>(B//c.x).bit_length()+1 and c.sigma%r**k)
    old,reg,sm,hi=T.ratio,T.O.owner_registry,T.small_rows,T.high
    literal=B//(c.x*c.d*extra);initial_gate=discount_gate(B,rows,c,n)
    def gate(q,k):
        if not initial_gate(q,k):return False
        w=q**k
        if w<=literal:return True
        v=T.R.C.valuation(c.d,q)
        return v<=k and c.x*(c.d//q**v)*w*extra<=B
    def net(q,k,targets,gaps,rows,out):
        if q not in n and not gate(q,k):return None
        return admissible_ratio(q,k,targets,gaps,rows,out)
    T.ratio,T.O.owner_registry=net,lambda:certify
    T.small_rows=lambda ts,gs,k,C:small_rows(T,ts,gs,k,min(C,cap),gate)
    T.high=lambda r,g,C,d,eu:hi(r,g,min(C,cap),d,eu)
    try:v=T.cost(rows,ts,hints=tuple(n))
    finally:T.ratio,T.O.owner_registry,T.small_rows,T.high=old,reg,sm,hi
    return dict(closed=True,no_ordinary_owner=True) if v is None else dict(closed=v[0]>B,floor=len(str(int(v[0])))-1)


def run(h,e,selected=()):
    scope,B,st,a,bank=branch(h,e);p=NEXT[e];assert a.d%p==0 and certify(p)
    live=[];results={}
    for k,ch,c in split(B,st,a,p):
        live.append(k)
        if selected and k not in selected:continue
        f=OUT.get(p,{}).get(k,());assert sigma(p,k)%prod(f)==0 and all(certify(q) for q in f)
        results[str(k)]=price(B,ch,c,bank|set(f))
        print(h,e,k,results[str(k)],flush=True,file=sys.stderr)
    return dict(scope=scope,owner=p,live=live,results=results,open=[k for k in live if not results.get(str(k),{}).get('closed')])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('h',type=int,choices=(2,6));p.add_argument('e',type=int,choices=tuple(NEXT));p.add_argument('k',type=int,nargs='*');p.add_argument('--check',action='store_true');a=p.parse_args()
    z=run(a.h,a.e,a.k)
    if a.check:assert not a.k and z==json.loads(Path(__file__).with_name(f'X8Further{a.h}x{a.e}Receipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
