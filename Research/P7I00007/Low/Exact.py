"""Two largest exact root valuations; only frozen data, no factoring."""
import gzip,json,sys
from math import prod,gcd
from pathlib import Path
from functools import cache
HERE=Path(__file__).resolve().parent
R=HERE.parents[1]; F=R/'FlashOvernight2400/Keys7low/718'
sys.path.insert(0,str(F)); import Verify718 as V
import Compose as C
B=10**2400; P=4534166740403
frozen=json.loads((F/'certs/Residual718.json').read_bytes())['rows']
chains=json.loads(gzip.decompress((F/'certs/ecpp718_subset.json.gz').read_bytes()));chains.update(json.loads((F/'certs/ecpp718_new.json').read_bytes()))
@cache
def prime(q):return V.prime_proof(q,chains)
BRANCHES={'3':((3,),(5,)), '5':((5,),(3,)), 'neither':((),(3,5))}

def setup(h,branch):
    present,bad=BRANCHES[branch]; row=frozen[str(h)]; fac={int(z):c for z,c in row['factors']}; s=C.State([(7,18),(P,h)],present=present,absent=bad)
    assert prime(P) and not s.conflict and row['complete'] and row['residual'] is None and all(prime(z) for z in fac) and prod(z**c for z,c in fac.items())==s.D==419*((P**(h+1)-1)//(P-1))
    k=sorted(set(fac)|set(present)); o=[]; reachable=set(k); edges=[(int(y),int(z)) for y,z in row['best_forest']['owners']]; head=row['best_forest']['head']
    while True:
        n=len(o)
        for y,z in edges:
            if z in reachable and y not in reachable and y not in s.bad:
                reachable.add(y);o.append((y,z))
        if len(o)==n:break
    C.validate_forest(s,k,o,head,prime)
    return s,k,o,head,sorted(fac,reverse=True)[:2]

def exps(s,z):
    es=[]; p=z; j=1
    while s.X*p<=B:
        if not j%2 or z%4==j%4==1:es.append(j)
        j+=1;p*=z
    return es

def restricted(s,k,o,head,axes):
    forest=C.Forest(s,k,o,head)
    def pair(z,j):
        if not C.permitted(z,j,s.bad) or (j%2 and not C.euler(z,s.bad)):return B+1,B+1
        S=C.sig_odd(z,j); n=z**j*C.nonsupport(S,forest.U)
        if n>B:return B+1,B+1
        if any((s.S*S)%q**(v+1)==0 for q,v in s.rows.items()):return B+1,B+1
        kids=[(q,C.valuation(S,q)) for q in forest.kids[z] if S%q==0]; plain=[forest.node(q,a,0) for q,a in kids]; w=n*prod(plain)
        if j%2:return B+1,min(w,B+1)
        flex=min([w]+[w//v*forest.node(q,a,1) for v,(q,a) in zip(plain,kids)])
        return min(w,B+1),min(flex,B+1)
    def join(items):
        w=forest.base*prod(x for x,y in items)
        return min(w,B+1),min([B+1,w]+[w//x*y for x,y in items])
    rest=join([(forest.node(z,forest.c[z],0),forest.node(z,forest.c[z],1)) for z in k if z not in axes]); tables=[{j:pair(z,j) for j in exps(s,z)} for z in axes]; return rest,tables

def pack(vals):
    # Runs are over actual integers with a constant (recorded) stride.
    a=list(vals);runs=[];i=0
    while i<len(a):
        d=a[i+1]-a[i] if i+1<len(a) else 1;j=i+1
        while j<len(a) and a[j]-a[j-1]==d:j+=1
        runs.append([a[i],a[j-1],d]);i=j
    return runs

def section(h,b):
    s,k,o,t,axes=setup(h,b);rest,tabs=restricted(s,k,o,t,axes);A,Y=axes
    by_set={};live=0; nlegal=0
    for i,(ap,af) in tabs[0].items():
        lhs=min(ap*rest[1],af*rest[0]); plain=ap*rest[0]; li=B//lhs;lp=B//plain
        # Exact valuation on the other axis must cover all known incoming sigma.
        toY=C.valuation(s.S*C.sig_odd(A,i),Y)
        ok=[]
        for j,(bp,bf) in tabs[1].items():
            if not(i%2 and j%2):nlegal+=1
            if j>=toY and (bp<=li or bf<=lp):
                if pow(Y,j+1,A**(i+1)*(Y-1))==(1 % (A**(i+1)*(Y-1))):continue
                ok.append(j)
        live+=len(ok);by_set.setdefault(tuple(ok),[]).append(i)
    return {'roots':k,'edges':len(o),'axes':axes,'domains':[pack(t) for t in tabs], 'euler_legal_pairs':nlegal,'surviving_pairs':live,'complement_groups':[{'first':pack(ix),'second':pack(jx)} for jx,ix in by_set.items()]}

def main():
    assert __debug__
    data={}
    for h in [12,6,2,4]:
        data[h]={}
        for b in BRANCHES:
            rec=section(h,b);data[h][b]=rec
            print(h,b,rec['surviving_pairs'],'/',rec['euler_legal_pairs'],flush=True)
    (HERE/'Certificate.json').write_text(json.dumps(data,indent=1)+'\n',encoding='utf-8')
if __name__=='__main__':main()
