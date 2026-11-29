"""Bound a component p^h with unknown exponent, without using any sigma(p^h).
Reuse a validated forest after erasing p as source, and stripping it from every raw target.
"""
import sys,json,math,functools
from pathlib import Path
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
from verify import row,rows,S,val
from extra_forest import packet,ck,vb,prime
@functools.cache
def price(i,p):
    br=packet['branches'][i];P=[tuple(z) for z in br['prefix']];s=vb.C.State(P,present=(p,));c=val(s.D,p)
    k=[q for q in br['roots'] if q!=p];active=set(k);e={};orig=dict(br['owners'])
    while True:
        new={q:r for q,r in orig.items() if q!=p and q not in active and r in active}
        if not new:break
        e.update(new);active.update(new)
    edges=list(e.items());head=int(br['head']);vb.C.validate_forest(s,k,edges,head,prime);b=vb.C.Forest(s,k,edges,head).lower()[0]
    assert b==independent(s,p,k,e,head)
    return b,c

def independent(s,p,roots,edges,head):
    # A missing exact row is not paid for. Only p is added to the support mask.
    pool=s.X*s.D*p*math.prod(edges);children={}
    for q,z in edges.items():children.setdefault(z,[]).append(q)
    @functools.cache
    def cell(q,c):
        ordinary=anyslot=ck.B+1
        for sp in (False,True):
            if sp and (s.fixed_euler or q%4!=1):continue
            h=c+((1-c)%4 if sp else c%2);step=4 if sp else 2
            for _ in range(head):
                size=q**h
                if size>=(anyslot if sp else ordinary):break
                g=S(q,h)//(2 if sp else 1);v=size*ck.nonsupport(g,pool)
                pairs=[cell(x,val(g,x)) for x in children.get(q,()) if g%x==0];v*=math.prod(x for x,y in pairs)
                if not sp:
                    ordinary=min(ordinary,v)
                    for x,y in pairs:anyslot=min(anyslot,v//x*y)
                anyslot=min(anyslot,v);h+=step
            anyslot=min(anyslot,q**h)
            if not sp:ordinary=min(ordinary,q**h)
        return ordinary,anyslot
    c=[val(s.D,q) for q in roots];z=s.X*(s.D//math.prod(q**a for q,a in zip(roots,c)));pairs=[cell(q,a) for q,a in zip(roots,c)];b=z*math.prod(x for x,y in pairs);return min([b]+[b//x*y for x,y in pairs])

def allowed(i,p,h):
    b,c=price(i,p);return b*p**(h-c)<=10**2400
