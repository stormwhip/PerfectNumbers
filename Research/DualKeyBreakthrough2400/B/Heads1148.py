"""Exact second pivot sieve and replay on authenticated subsets of frozen forests."""
import sys,gzip,json
from pathlib import Path
from functools import cache
HERE=Path(__file__).resolve().parent;R=HERE.parents[1];OLD=R/'UnifiedEvening2400/B';sys.path.insert(0,str(OLD));from Eleven48 import C,Recheck,T,B,child_domain,exact_absence_bound
F=(4,12,16);P4=(14359861,2883384765783861777726991,2477711521657197163380168894425156018102295753477973013604753196523717531);K={4:P4[-1],12:7069630231,16:20639}
from math import gcd,isqrt,prod
@cache
def pock(n):
    if n<2**32:return n>=2 and all(n%z for z in range(2,isqrt(n)+1))
    g=json.loads((HERE/'Pock1148.json').read_bytes())[str(n)];f=1
    for p,e in sorted([(int(p),e) for p,e in g.items()],reverse=True):
        assert 1<p<n and e>0 and pock(p) and (n-1)%p**e==0
        assert any(pow(a,n-1,n)==1 and gcd(pow(a,(n-1)//p,n)-1,n)==1 for a in range(2,1000));f*=p**e
        if f*f>n:return True
    return False
@cache
def bank():
    d=json.load(gzip.open(OLD/'Slim/F10.json.gz'));return d

def forest(rows):
    s=C.State(rows);d=bank();k=K[rows[1][1]];vertices={y for y,z in d['edges']}|set(d['roots'])|{k}|(set(P4) if rows[1][1]==4 else set());roots=sorted(y for y in vertices if s.D%y==0 and y not in s.rows);seen=set(roots);edges=[]
    while True:
        new=[(y,z) for y,z in d['edges'] if z in seen and y not in seen and y not in s.rows and y not in s.bad];
        if not new:break
        edges+=new;seen.update(y for y,z in new)
    return s,roots,edges

@cache
def prime(y):return pock(y) if y in P4 else Recheck(bank()['ecpp'],{}).prime(y)
def main():
    ans={}
    for f in F:
        P=[(11,48),(T,f)];r=K[f];s,roots,edges=forest(P);assert prime(T) and prime(r);dom,tail=child_domain(P,s.bad,r);print('HEAD',f,'pivot',r,'direct',len(dom),'tail',tail,flush=True)
        C.validate_forest(s,roots,edges,96,prime);base=C.Forest(s,roots,edges,96).lower()[0];print('direct floor',len(str(base))-1,'roots/edges',len(roots),len(edges),flush=True)
        # A lower bound for fixed next exponent h follows by enforcing h on this root only; remaining anonymous part of that root's sigma is already charged in node().
        ff=C.Forest(s,roots,edges,96);vs={z:ff.node(z,c,0) for z,c in ff.c.items() if z!=r};v0=ff.base
        for v in vs.values():v0*=v
        v1=min([v0]+[v0//v*ff.node(z,ff.c[z],1) for z,v in vs.items()]);left=[]
        for key in dom:
            h=int(key); sig=C.sig_odd(r,h); val=r**h*C.nonsupport(sig,ff.U)
            # r is not an owner of other nodes in this graft (else forgo their charge).
            if val*(v0 if h%2 else v1)<=B:left.append(h)
        ans[f]={'next':r,'domain':sorted(map(int,dom)),'remain':sorted(left),'floor':len(str(base))-1,'tail':tail};print('refined',len(left),sorted(left),flush=True)
    return json.loads(json.dumps(ans))
if __name__=='__main__':
    assert __debug__;sys.set_int_max_str_digits(0);x=main();out=HERE/'Heads1148.json'
    if '--record' in sys.argv:out.write_text(json.dumps(x,separators=(',',':'))+'\n',encoding='utf8')
    else:assert x==json.loads(out.read_bytes())
