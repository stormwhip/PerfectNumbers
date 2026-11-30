"""Cofactor-power CRT: a uniform q bound, no factor search heuristics in acceptance."""
from functools import cache
from math import gcd,isqrt
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent;B=10**2400;p,s=31,3229
X=p**268*s**102; A=(p**269-1)//(30*s); C=(s**103-1)//3228;L=X*A*C;R=10**11+1;K=10**56
@cache
def root(n,d):
    if n<2 or d==1:return n
    if d==2:return isqrt(n)
    a=1<<((n.bit_length()+d-1)//d)
    while True:
        w=((d-1)*a+n//a**(d-1))//d
        if w>=a:return a
        a=w
@cache
def phi(n):return sum(gcd(n,t)==1 for t in range(1,n+1))

def census(Q):
    assert Q>max(A,C,6000) and L*2*Q**2>3*B
    bins={}
    for Z,l in [(A,269),(C,103)]:
        for h in range(2,6000,2):
            if R**h*Q*X>B:break
            for d in range(3,h+2,2):
                if (h+1)%d:continue
                # Phi_d(r) <= (r+1)^phi(d), lower r satisfying this necessary inequality.
                r=max(R,root(Q-1,phi(d)))
                for c in range(1,h+1):
                    if r**c*R>Z:break
                    for a in [1,2]:
                        if a==2 and c%2==0:continue
                        if r**c*R**a>Z or L*Q*K*R**(3-a)*r**(h-c)>B:continue
                        U=root(Z//r**c,a);bins[l,c,a]=max(bins.get((l,c,a),0),U)
    return bins

P=[i for i in range(3,5000) if all(i%j for j in range(2,isqrt(i)+1))]

def sieve(l,c,a,U):
    Z=A if l==269 else C;residue=[1];mod=2*l;available=[]
    for t in P:
        if t==l or Z%t==0:continue
        d=gcd(t-1,c)
        if d<=1:continue
        ok={y for y in range(1,t) if pow(Z*pow(y,-a,t)%t,(t-1)//d,t)==1}
        available.append((t,ok))
        if len(available)>=45:break
    # Minimize exact enumeration cost (ordering heuristic only); all discarded CRT classes violate a necessary condition.
    used=[]
    while True:
        old=len(residue)*((U-1)//mod+1);step,t,ok=min(((len(o)*((U-1)//(mod*t)+1),t,o) for t,o in available),key=lambda w:(w[0],w[1]))
        if step*len(residue)>=old or len(residue)*len(ok)>250000:break
        inv=pow(mod,-1,t);crt=[]
        for x in residue:
            for y in ok:
                z=x+mod*((y-x)*inv%t)
                if z<=U:crt.append(z)
        mod*=t;residue=crt;used.append(t);available=[v for v in available if v[0]!=t]
        if not residue:return dict(primes=used,candidates=0,tested=0,upper=str(U))
    remain=sum(max(0,(U-(x+mod*max(0,(R-x+mod-1)//mod)))//mod+1) for x in residue)
    if remain>8_000_000:return dict(undecided=True,candidates=remain,upper=str(U),primes=used)
    yes=0; aux=sorted(available,key=lambda t:len(t[1])/t[0])[:6]
    for x in residue:
        for y in range(x+mod*max(0,(R-x+mod-1)//mod),U+1,mod):
            if all(y%t in ok for t,ok in aux):
                yes+=1
                if Z%(y**a)==0:
                    n=Z//y**a;assert root(n,c)**c!=n,(l,c,a,y)
    return dict(primes=used,extra=[t for t,o in aux],candidates=remain,tested=yes,upper=str(U))

def run(qexp):
    out=[]
    for (l,c,a),U in sorted(census(10**qexp).items()):
        v=sieve(l,c,a,U);out.append(dict(ell=l,c=c,a=a,**v));print(l,c,a,len(str(U)),v.get('undecided',False),v['candidates'],v.get('tested'),flush=True)
    return dict(cutoff=qexp,bins=out,proved=all(not r.get('undecided') for r in out))
if __name__=='__main__':
    assert __debug__;qexp=int(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1].isdigit() else 595;z=run(qexp);f=H/'PowerCofactor.json'
    if '--record' in sys.argv:f.write_text(json.dumps(z,indent=2)+'\n',encoding='utf8')
    elif '--explore' not in sys.argv:assert json.loads(f.read_bytes())==z
    print('all bins excluded',z['proved'])
