"""Independent stdlib high-fiber price recurrence; `-I -S -B Verify.py`."""
import json,sys,gzip,hashlib
from pathlib import Path
from math import prod,gcd,isqrt,log10
from functools import cache
H=Path(__file__).resolve().parent; R=H.parents[1];sys.path.insert(0,str(R/'ProofTreeV22'));sys.path.insert(0,str(H.parent))
from BigPrime import prime64,certify_ecpp
import Windows
P=Windows.P;B=Windows.B;hs=(28,30,36,40,42)
@cache
def s(z,k):return (z**(k+1)-1)//(z-1)
def price(j,i,bans=(),present=(),mode='net',record=False):
    h=j['h'];X=7**18*P**h;D=419*s(P,h);Q=2*P**i-1;roots=set(j['roots'])|set(present);nodes=set(roots); ch={}
    # Ban cuts an impossible subtree; present promotes the node to an independent root.
    cut=set(bans);ban=19*prod(bans);old={c:z for c,z in j['edges']};
    for c,z in list(old.items()):
        if c in roots:continue
        if z in nodes and z not in cut and c not in cut:nodes.add(c);ch.setdefault(z,[]).append(c)
    support=X*D*prod(nodes);outside=D
    for r in roots:
        while outside%r==0:outside//=r
    @cache
    def strip(v):
        while (g:=gcd(v,support))>1:v//=g
        return v
    @cache
    def node(z):
        if z in cut:return B+1,None
        best=B+1;arg=None;k=2
        while z**k<best:
            S=s(z,k)
            if gcd(S,ban)==1:
                kids=[c for c in ch.get(z,()) if S%c==0];v=z**k*prod(node(c)[0] for c in kids)
                if mode=='net':
                    C=strip(S)
                    # remove potential q; q=1 mod 4 and -1 mod P^i. A congruence argument says q cannot divide C if a candidate cofactor cannot fit.
                    if C<Q or Q*((-C)%P**i or P**i)>C:v*=C
                if v<best:best,arg=v,(k,kids)
            k+=2
        return best,arg
    b=prod(node(r)[0] for r in roots)
    if record:return b,node
    return b*(outside if mode=='net' else 1)

def verify():
    if not __debug__:raise RuntimeError('assertions required')
    windows=Windows.calculate();book=json.loads((H/'Prime.json').read_bytes());out={}
    @cache
    def prime(z):
        if z<2**64:return prime64(z)
        if str(z) in book['ecpp']:return certify_ecpp(z,book['ecpp'][str(z)])
        f=1;qs=set()
        for q,e,a in book['pock'][str(z)]:
            assert q not in qs and q<z and prime(q) and e>=1 and pow(a,z-1,z)==1 and gcd(pow(a,(z-1)//q,z)-1,z)==1
            qs.add(q);f*=q**e
        return (z-1)%f==0 and f*f>z
    for h in hs:
        j=json.loads((H/f'F{h}.json').read_bytes());roots=set(j['roots']);D=419*s(P,h);X=7**18*P**h;n=set(roots);Q0=2*P**min(map(int,windows[str(h)]['windows']))-1
        assert j['h']==h and len(roots)==len(j['roots']) and all(D%q==0 and D%(q*q)!=0 for q in roots)
        for c,z in j['edges']:
            assert z in n and c not in n and D%c;n.add(c)
        assert all(prime(q) and q not in (2,7,19,P) and q<Q0 and pow(q,247,P)!=1 for q in n)
        rows={};U=windows[str(h)];
        for i,alphas in U['windows'].items():
            assert alphas==[1];i=int(i);Q=2*P**i-1;t=h-1-i
            # No need to rely on the optional 3/5/11... splitting to judge a whole fiber.
            for bn,pr in [((),())]:
                F=price(j,i,bn,pr,'pure');N=price(j,i,bn,pr,'net');
                b=max(X*Q*F*P**(12*t)*U['U_denominator']//U['U_numerator'],X*Q*N)
            rows[i]=[b>B,len(str(b))-1]
        out[h]=rows;print(h,'proven closed i', [k for k,(good,_) in rows.items() if good],'open bounds',[(k,v) for k,(good,v) in rows.items() if not good])
    return out
if __name__=='__main__':verify()
