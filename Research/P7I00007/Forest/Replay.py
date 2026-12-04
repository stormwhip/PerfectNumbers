"""Pure integer replay. Run: python -I -S -B Research/P7I00007/Forest/Replay.py"""
from functools import cache
from hashlib import sha256
from math import gcd, prod, log10
from pathlib import Path
import json, sys
H=Path(__file__).resolve().parent; R=H.parents[1]
sys.path.insert(0,str(R/'ProofTreeV22'))
from BigPrime import certify_ecpp, prime64
P=4534166740403; SAT=1657512883366138664291; X=7**18*P**58; B=10**2400
A0=(P**59-1)//(P-1); A=A0//SAT; roots=(419,SAT)

def loss_one():
    # Sat demand t <= 6; for each supplier use min(t,valuation). If z^e <
    # P^(12u), z < P^u since e>=12. Thus test the unique least nonnegative
    # residue of every exact-order Hensel class, even if composite.
    f=(2,13,19,15913,576791);assert prime64(P) and prod(f)==P-1 and all(prime64(q) for q in f)
    assert all(pow(2,(P-1)//q,P)!=1 for q in f) and 3**(15913-1)>B and P>15913
    for o in (13,19,247):
        for j in range(1,o):
            if gcd(j,o)!=1:continue
            a=pow(2,j*((P-1)//o),P); m=P
            for u in range(1,7):
                assert 0<a<m and pow(a,o,m)==1
                assert a in (7,19,P) or a%2==0 or a**(o-1)>=P**(12*u) or any(pow(b,a-1,a)!=1 and a!=b for b in (2,3,5,7,11))
                n=m*P;a=(a-((pow(a,o,n)-1)%n)*pow(o*pow(a,o-1,n),-1,n))%n;m=n

def replay():
    if not __debug__:raise RuntimeError('verification requires enabled assertions')
    assert A0%SAT==0 and A%SAT!=0 and gcd(419,A0)==1 and (7**19-1)//6==419*P
    raw=(R/'FlashOvernight2400/Keys7low/718/certs/Closed718_h8.json').read_bytes()
    assert sha256(raw).hexdigest()=='64e2ac5961f443b8d47145ac5147c56b1f7126a0a14e735360db0ee8afbacb8e'
    def frozen(path,digest):
        data=path.read_bytes().replace(b'\r\n',b'\n');assert sha256(data).hexdigest()==digest,path
        return json.loads(data)
    old=json.loads(raw);reg=frozen(R/'Dec04Frontier2400/LowKeys/Registry.json','5dc20f160216720cb857b5cad0f45493ba2b6a2dcfd5a0ecf531b3e63a2bdbaa')['ecpp']
    pkt=frozen(H/'Grown.json','4b2c9c2ecf9058ab26921a35d1b8d7f6dd10e43ae1b7a779ae75469016fc5d62');ecpp=old['ecpp']|reg
    @cache
    def prime(c):
        if c<2**64:return prime64(c)
        if str(c) in ecpp:return certify_ecpp(c,ecpp[str(c)])
        rows=pkt['pock'][str(c)];qs=set();F=1
        for q,e,a in rows:
            assert type(q)==type(e)==type(a)==int and e>0 and 1<q<c and q not in qs and prime(q);qs.add(q);F*=q**e
            assert pow(a,c-1,c)==1 and gcd(pow(a,(c-1)//q,c)-1,c)==1
        return F*F>c and (c-1)%F==0
    edges=[tuple(pair) for pair in pkt['edges']]; children={}; nodes=set(roots)
    for c,z in edges:
        assert c not in nodes; nodes.add(c);children.setdefault(z,[]).append(c)
    assert all(prime(z) and z not in (2,7,19,P) and z<2*P**51-1 and A%z and pow(z,247,P)!=1 for z in nodes)
    seen=set();todo=list(roots)
    while todo:
        z=todo.pop();assert z not in seen;seen.add(z);todo.extend(children.get(z,()))
    assert seen==nodes
    def price(ch):
        @cache
        def local(z):
            k=2;best=B+1
            while z**k<best:
                s=(z**(k+1)-1)//(z-1)
                if s%19:best=min(best,z**k*prod(local(c) for c in ch.get(z,()) if s%c==0))
                k+=2
            return best
        return tuple(map(local,roots))
    historic={}
    for c,z in old['owners']:historic.setdefault(int(z),[]).append(int(c))
    baseline=price(historic); masses=price(children); M=prod(masses)
    assert len(nodes)==483 and masses==(137789273952138289968081184004155819175244894232625308842746136558171343804317035131201247241408238287799890721,4444147051904936136420489231421568209103712616958922422663514758578637460158583556830107964429953112365181030918650557163511012824750461204810378642969357701935752044276961249)
    print('nodes',len(nodes),'historic',*[round(log10(m),6) for m in baseline], 'grown',*[round(log10(m),6) for m in masses],'total',round(log10(M),6))
    loss_one(); opened=[]; table=[]
    for i in range(51,58):
        row=[];Q=2*P**i-1
        # Y contains the entire q-supplying atom and all ordinary P suppliers,
        # so q P^(57-i) | sigma(Y) <= 2Y. Independent of the price loss.
        assert X*Q**2*P**(57-i)*M>2*B
        for u in range(58-i):
            t=57-i-u; numerator=2*X*Q**2*P**(u+12*t); denominator=3
            target=denominator*B//numerator+1
            closes=numerator*M>denominator*B or X*Q*A*M>B
            if not closes:opened.append((i,u))
            row.append((u,round(log10(target),3),closes)); table.append((i,u,target,closes))
        print(i,row)
    assert len(table)==28 and not opened
    print('open',opened,'full closure',not opened);return masses,opened
if __name__=='__main__':replay()
