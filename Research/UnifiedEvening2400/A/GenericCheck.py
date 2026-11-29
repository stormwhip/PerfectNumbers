"""Compact independent verifier for arbitrary-depth frontier; no dependencies on discovery.
Selected prefixes and split pivots supplied in JSON remain untrusted. Every domain regenerated."""
from pathlib import Path
from functools import cache
from fractions import Fraction
import json,sys,math,gzip
here=Path(__file__).resolve().parent;R=here.parents[1];sys.path.insert(0,str(R/'Nov25'/'Compose'));import Compose as C
sys.path.insert(0,str(R/'Night2400'/'A'));from MaskedForest import exact_absence_bound
from math import gcd,prod
B=10**2400

def state(pf):
    X=prod(p**k for p,k in pf); A=prod((p**(k+1)-1)//(p-1) for p,k in pf);S=A//2;D=S//gcd(S,X);return X,A,S,D

def go(file,only_h=None):
    with gzip.open(file,'rt') as f:pk=json.load(f)
    book=pk['certs'];t=11842464881317660217;z=22686714332026169
    @cache
    def prime(p):
        n=p
        if n>=2**64:
            for a in book[str(p)]:assert a[0]==n;n=C.pc.level(*a)
        assert C.pc.prime64(n);return True
    assert __debug__ and prime(19) and prime(t) and prime(z) and (t+1)//2==3**2*29*z
    def validate(pf,rec):
        s=C.State(pf);assert not s.conflict;K=rec['roots'];edges=rec['edges'];head=rec['head'];C.validate_forest(s,K,edges,head,prime);assert all(s.D%p==0 for p in K);n,d=1,1
        for p,h in pf+[(p,2) for p in K]:n*=C.sigma(p,h);d*=p**h
        if n>2*d:return B+1
        absent=rec.get('absent',[]);assert all(prime(v) and v not in dict(pf) and v not in K and n*C.sigma(v,2)>2*d*v**2 for v in absent)
        bad=set(absent)|{v for v,h in pf if C.valuation(s.S,v)==h};s.bad=tuple(bad);b=C.Forest(s,K,edges,head).lower()[0];assert b==exact_absence_bound(pf,K,edges,head,bad,B);return b
    def graft(pf,idx):
        r=pk['trees'][idx];s=C.State(pf);vs=set(r['roots'])|{a for a,b in r['edges']};roots=sorted(a for a in vs if a not in s.rows and s.D%a==0);seen=set(roots);edges=[]
        for _ in range(len(vs)):
            new=[(a,b) for a,b in r['edges'] if b in seen and a not in seen and a not in s.rows]
            if not new:break
            assert len(set(a for a,b in new))==len(new);seen.update(a for a,b in new);edges.extend(new)
        return dict(roots=roots,edges=edges,head=r['head'])
    leaves=[];stats={'closures':0,'raw':0,'raw_tails':0}
    def walk(pf,inherited=None):
        if only_h is not None and len(pf)>2 and pf[2][1]!=only_h:return
        iden=';'.join(f'{p}:{k}' for p,k in pf[2:]);node=pk['nodes'].get(iden,{})
        for ix in reversed(node.get('forests',[])):
            if validate(pf,pk['trees'][ix])>B:stats['closures']+=1;return
        if inherited is not None and validate(pf,graft(pf,inherited))>B:stats['closures']+=1;return
        if 'pivot' not in node:leaves.append(pf[2:]);return
        p=node['pivot'];X,A,S,D=state(pf);assert p not in dict(pf) and prime(p) and D%p==0;c=C.valuation(D,p);k=c;stats['raw_tails']+=1
        # Lower bound for all hypothetical h: erase pivot/branch and suppress p in raw charges.
        # Ghost is purely a speed optimization. Its measured cost charges p only through D.
        G=X*D
        if 'inherit' in node:
            tr=pk['trees'][node['inherit']];st=C.State(pf,present=(p,));K=[z for z in tr['roots'] if z!=p and z not in st.rows and D%z==0];seen=set(K);ee=[]
            for _ in range(len(tr['edges'])+1):
                nxt=[(a,b) for a,b in tr['edges'] if b in seen and a not in seen and a!=p and a not in st.rows and D%a];
                if not nxt:break
                seen.update(a for a,b in nxt);ee+=nxt
            C.validate_forest(st,K,ee,tr['head'],prime);g=C.Forest(st,K,ee,tr['head']).lower()[0]
            # Independent evaluator receives p as an additional part of the support mask,
            # via its own root-erased recurrence (no future sigma(p^h) is included).
            sys.path.insert(0,str(here));from ghost import independent
            assert g==independent(st,p,K,dict(ee),tr['head']);G=max(G,g)
        while G*p**(k-c)<=B:
            if k%2==0:
                child=pf+[(p,k)];Y,A1,S1,D1=state(child)
                if A1<=2*Y and gcd(Y,D1)==1 and Y*D1<=B:walk(child,node.get('inherit'))
                else:stats['raw']+=1
            k+=1
    walk([(19,432),(t,1)]);return leaves,stats
if __name__=='__main__':print(go(Path(sys.argv[1])))
