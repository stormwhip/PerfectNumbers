"""A strengthened per-node cap/abundance + rough components search of persisted cube leaves."""
from FrozenCore import *
from fractions import Fraction as F
from StrengthCore import abundance, first, block_groups, least_factor_floor, phi
from math import prod,gcd,isqrt


def support_context(s,rr):
    hs={p:max(1,C.valuation(s.D,p)) for p in rr}; pf={p:C.valuation(s.D,p) for p in rr}
    ab0=prod(abundance(p,e) for p,e in s.rows.items());ab={};ds={}
    for z,h in hs.items():
        a=abundance(z,first(z,h,False,s.bad));ab[z]=a
        if not s.fixed_euler and (f:=first(z,h,True,s.bad)) is not None:
            ds[z]=min(F(1),abundance(z,f)/a)
    return dict(hs=hs,ab=ab,ab0=ab0*prod(ab.values()),ds=ds,pf=pf)

def strengthened(s,rr,ed,head,R):
    ctx=support_context(s,rr)
    if ctx['ab0']*min([F(1),*ctx['ds'].values()])>2:return B+1,0,0
    # A support root's guaranteed valuation is max(1,v_D), while the
    # already bought valuation in the fixed sigma product is exactly v_D.
    n,plain,_=bound_present(s,rr,ed,head,ctx)
    U=s.D//prod(z**v for z,v in ctx['pf'].items())
    assert gcd(U, s.X*prod(rr)*prod(a for a,b in ed))==1
    nonE=[];maybeE=[]
    for v in block_groups(s,U):
        if isqrt(v)**2==v:continue
        t=least_factor_floor(v,R)
        (nonE if v%4==3 else maybeE).append(t)
    k=prod(nonE)*prod(maybeE);l=k//max([1,*maybeE])
    if s.fixed_euler:return n*k,n,plain
    return min(n*k,plain*l),n,plain

# The same locally filtered forest as strength.bound but fixes the two
# necessary bookkeeping changes for independently supplied support roots.
def bound_present(s,roots,edges,head,ctx):
    from functools import cache
    nodes=set(roots)|{a for a,b in edges}
    pool=s.X*s.D*prod(a for a,b in edges)*prod(s.present-s.rows.keys())
    kids={p:[] for p in nodes}
    for a,b in edges:kids[b].append(a)
    childprod={p:prod(kids[p]) for p in nodes}
    cap=[p**(f-C.valuation(s.S,p)+1) for p,f in s.rows.items()]
    ab={p:ctx['ab0']/ctx['ab'].get(p,1) for p in nodes}
    ab0={p:ab[p]*min([F(1),*(d for z,d in ctx['ds'].items() if z!=p)]) for p in nodes}
    @cache
    def local(z,f,odd):
        if not C.permitted(z,f,s.bad):return None
        if (ab[z] if odd else ab0[z])*abundance(z,f)>2:return None
        S=C.sig_odd(z,f)
        if any(S%m==0 for m in cap):return None
        u=C.nonsupport(S,pool);g=gcd(S,childprod[z]);live=[]
        if g>1:live=[(p,C.valuation(S,p)) for p in kids[z] if g%p==0]
        return z**f*u,live
    @cache
    def node(z,h):
        even=opt=B+1
        for odd in (False,True):
            if odd and (s.fixed_euler or not C.euler(z,s.bad)):continue
            step=4 if odd else 2;f=h+((1-h)%4 if odd else h%2);n=0
            while n<head and z**f<(opt if odd else even):
                r=local(z,f,odd)
                if r:
                    a,c=r;n+=1;u=[node(z0,k) for z0,k in c];a*=prod(b for b,d in u)
                    if not odd:
                        even=min(even,a);a=min([a]+[a//b*d for b,d in u])
                    opt=min(opt,a)
                f+=step
            if not odd:even=min(even,z**f)
            opt=min(opt,z**f)
        return even,opt
    ps=[node(z,h) for z,h in ctx['hs'].items()]
    U=s.D//prod(z**e for z,e in ctx['pf'].items());a=s.X*U*prod(b for b,d in ps)
    b=min([a]+[a//x*y for x,y in ps]);node.cache_clear();local.cache_clear()
    return b,a,U


def main():
    from scan import clock
    raw=load(HERE/'cubes46-open.json')
    for tag in sys.argv[1:] or list(raw):
        p=HERE/f'cube-improved-{tag}.json';r=load(p) if p.exists() else raw[tag];cnt=0;left=[]
        for m,u in r['branches']:
            if u['method']!='open':continue
            clock();pres=[q for i,q in enumerate(r['support']) if m>>i&1];ab=[q for q in r['support'] if q not in pres]
            s=C.State([tuple(t) for t in r['rows']],present=pres,absent=ab)
            n,v,w=strengthened(s,u['roots'],u['owners'],u['head'],10**6)
            if n>B:
                u['method']='strong';u['lower']=str(n);u['trial']=10**6;cnt+=1
            else:left.append([m,len(str(n))-1,len(str(v))-1,len(str(w))-1])
        (HERE/f'cube-strong-{tag}.json').write_text(json.dumps(r,separators=(',',':')))
        if not left:(HERE/f'cube-closed-{tag}.json').write_text(json.dumps(r,separators=(',',':')))
        print(tag,'new leaves',cnt,'open',left,flush=True)

if __name__=='__main__':main()
