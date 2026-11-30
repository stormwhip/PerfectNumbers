"""Independent DP on PR19 frozen fifth-power donor for E's new (7,34) cells.
Reconstruct donor reachability and root valuations; imported cert routine only for ECPP.
Use only the given donor incidences; reachability alone never activates a child.
"""
from pathlib import Path
from collections import defaultdict
from functools import cache
from math import prod,gcd,isqrt
import sys,json,gzip
from SevenDomain import T,Q,R,PIV,form,main as sevenmap,B
H=Path(__file__).resolve().parents[2];D=H/'AstraFinalAfternoon2400/Overnight7ThirtyFour';sys.path.insert(0,str(D));from Recheck import Recheck
pack=json.load(gzip.open(D/'Sealed7x34v2.json.gz'));donor=next(r['tree'] for r in pack['records'] if r['f']==78);cert=cache(Recheck(pack['ecpp'],pack['pocklington']).prime)
roots0=[29,2801,4733,R,T];xs=[1566031,22497571,69518231,4789973,1686625754287,3331178111,4357523,60554071,38619629]
def val(x,p):
    h=0
    while x%p==0:x//=p;h+=1
    return h

def strip(x,base):
    while (d:=gcd(x,base))>1:x//=d
    return x

def lower(rows,extra,don=donor,head=None,bad=(19,),forced=None,checker=cert):
    forced=forced or {}
    fixed=dict(rows); assert all(p not in bad for p in fixed)
    x=prod(p**a for p,a in rows);outputs=prod(((p**(a+1)-1)//(p-1))//(2 if a%2 else 1) for p,a in rows);d=strip(outputs,prod(fixed));assert not any(outputs%p**(a+1)==0 for p,a in rows) and gcd(outputs,prod(bad))==1
    edges=don['owners'];parents=dict(edges);assert len(edges)==len(parents);allv=(set(parents)|set(don['roots'])|set(extra))-fixed.keys()-set(bad)
    assert set(forced)<=allv; roots={p for p in allv if d%p==0}|set(forced); kids=defaultdict(list)
    for p,z in edges:
        if p in allv and p not in roots and z in allv:kids[z].append(p)
    todo=list(roots);seen=set()
    for p in todo:
        assert p not in seen and checker(p);seen.add(p);todo.extend(kids[p])
    cap=B+1; sup=x*d*prod(seen-roots)*prod(forced);base=x*strip(d,prod(roots));kh={p:prod(kids[p]) for p in seen};head=head or don['head'];forbid=prod(bad)
    @cache
    def quote(p,lo,spare):
        best=cap
        for special in ([False,True] if spare and p%4==1 and gcd(p+1,forbid)==1 else [False]):
            step=4 if special else 2;h=lo+((1 if special else 0)-lo)%step;c=0
            while c<head and p**h<best:
                y=(p**(h+1)-1)//(p-1)//(2 if special else 1)
                if gcd(y,forbid)==1:
                    c+=1;v=p**h*strip(y,sup);rv=[];pool=gcd(y,kh[p])
                    if pool>1:
                        for t in kids[p]:
                            if pool%t:continue
                            a=val(y,t);u=quote(t,a,False);v*=u
                            if spare and not special:rv.append((u,quote(t,a,True)))
                    best=min(best,v,*[v//u*w for u,w in rv])
                h+=step
            best=min(best,p**h)
        return best
    ds=[(p,max(val(d,p),forced.get(p,0))) for p in roots];core=base*prod(quote(p,a,False) for p,a in ds);fixed_e=any(h%2 for _,h in rows)
    return min([core]+([] if fixed_e else [core//quote(p,a,False)*quote(p,a,True) for p,a in ds]))

def run_grid(h,ks=None):
    rem=sevenmap()['ordered_grid'][h]['remaining']; ks=ks if ks is not None else rem
    assert set(ks)<=set(rem);won=[]
    for k in ks:
        v=lower([(7,34),(T,24),(Q,h),(R,k)],roots0+[5,101]);print('grid',h,k,len(str(v))-1,v>B,flush=True)
        if v>B:won.append(k)
    print('verified',h,won,'of',len(rem),flush=True)
if __name__=='__main__':
    if not __debug__:raise SystemExit('assertions required')
    if sys.argv[1]=='primary':
        from FifthCheck import prime
        for k in map(int,sys.argv[2:]):
            extra=[p for p in range(3,100000,2) if prime(p)]+xs+roots0+[7,43,31333,19131421,405179025475635209]
            v=lower([(7,34),(T,6),(PIV[6],k)],extra);assert v>B;print('primary 6',k,len(str(v))-1,flush=True)
    elif sys.argv[1]=='axis':
        from FifthCheck import prime
        from fractions import Fraction as F
        small=[p for p in range(3,100000,2) if prime(p)]
        extra=small+xs+roots0+[5,101,19235220987001,Q];don=next(r['tree'] for r in pack['records'] if r['f']==52)
        for k in map(int,sys.argv[2:]):
            rows=[(7,34),(T,24),(Q,k)];x,d=form(rows);kn={p for p in extra if d%p==0};fixed=set(dict(rows)); sp=any(h%2 for _,h in rows)
            assert all(cert(p) for p in kn)
            def over(ps):
                v=F(prod((p**(e+1)-1)//(p-1) for p,e in rows),x)*prod(F(p*p+p+1,p*p) for p in ps)
                return min([v]+([] if sp else [v*p*(p+1)/(p*p+p+1) for p in ps if p%4==1]))>2
            if over(kn):print('axis',k,'abundance',flush=True);continue
            bad={19}|{p for p in small[:25] if p not in kn|fixed and over(kn|{p})};v=lower(rows,extra,don=don,head=96,bad=bad);print('axis',k,len(str(v))-1,flush=True);assert v>B
    else:run_grid(int(sys.argv[1]),list(map(int,sys.argv[2:])) or None)
