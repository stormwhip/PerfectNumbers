"""Cold stdlib h40 exclusion. python -I -S -B Research/P7I00007/HighNext/Verify40.py"""
import json,sys,hashlib
from math import prod,gcd,log10
from functools import cache
from pathlib import Path
H=Path(__file__).resolve().parent;R=H.parents[1];sys.path[:0]=[str(R/'ProofTreeV22'),str(H.parent)]
from BigPrime import prime64,certify_ecpp
import Windows
P=4534166740403;B=10**2400;z=210745284901;Q=2*P**30-1;dmod=P**30
@cache
def sigma(p,k):return (p**(k+1)-1)//(p-1)
def v(n,p):
    c=0
    while n%p==0:n//=p;c+=1
    return c

def verify(pkt):
    assert (pkt['h'],pkt['i0'],pkt['sat'],pkt['tail'])==(40,30,z,90)
    assert Windows.P==P and Windows.B==B and prime64(z) and prime64(P) and sigma(7,18)==419*P
    W=Windows.calculate()['40']['windows'];assert W=={str(i):[1] for i in range(30,40)}
    X=7**18*P**40;D=419*sigma(P,40);assert gcd(X,D)==1 and D%z==0 and D%z**2
    assert X*(D//z)*Q*z**88<=B<X*(D//z)*Q*z**90 and set(map(int,pkt['cases']))==set(range(2,90,2))
    # In the exterior Euler windows 3,5 are ordinary. 3^2 and 5^2 together already imply excess abundance with 7^18.
    assert sigma(7,18)*13*31>2*7**18*9*25
    @cache
    def prime(p):
        if p<2**64:return prime64(p)
        if str(p) in pkt['ecpp']:return certify_ecpp(p,pkt['ecpp'][str(p)])
        qs=set();F=1
        for t,e,a in pkt['pock'][str(p)]:
            assert t not in qs and 1<t<p and e>=1 and prime(t) and pow(a,p-1,p)==1 and gcd(pow(a,(p-1)//t,p)-1,p)==1
            qs.add(t);F*=t**e
        return F*F>p and (p-1)%F==0
    def no_euler(a):
        # If q|a then a/q = -a mod P^30 and q>=Q.
        return a<Q or Q*((-a)%dmod or dmod)>a
    taken=[];reject=[]
    for k in range(2,90,2):
        C=pkt['cases'][str(k)];S=sigma(z,k);xx=X*z**k;Sfix=sigma(7,18)*sigma(P,40)*S
        if Sfix%19==0 or any(v(Sfix,p)>e for p,e in ((7,18),(P,40),(z,k))) or Sfix%15==0:
            assert C['type']=='conflict';reject.append(k);continue
        assert C['type']=='forest';A=Sfix//gcd(xx,Sfix);roots=set(C['roots']);assert len(roots)==len(C['roots']) and roots
        # If 3 or 5 already divides sigma(prefix), the other cannot divide N.
        ban=19*(5 if Sfix%3==0 else 3 if Sfix%5==0 else 1)
        nodes=set(roots);ch={};o={}
        for c,a in C['edges']:
            assert c not in nodes and c!=a and A%c;nodes.add(c);ch.setdefault(a,[]).append(c);o[c]=a
        todo=list(roots);seen=set()
        while todo:
            p=todo.pop();assert p not in seen;seen.add(p);todo.extend(ch.get(p,()))
        assert seen==nodes and all(2<p<Q and p not in (7,19,P,z) and prime(p) for p in nodes)
        assert all(A%p==0 for p in roots)
        ext=A;floor={}
        for p in roots:
            a=v(A,p);ext//=p**a;floor[p]=max(2,a+a%2)
        support=xx*A*prod(nodes)
        @cache
        def clean(s):
            while (g:=gcd(s,support))!=1:s//=g
            return s
        @cache
        def local(p):
            if ban%p==0:return B+1
            e=floor.get(p,2);best=B+1
            while p**e<best:
                s=sigma(p,e)
                if gcd(s,ban)==1:
                    t=clean(s);w=p**e*(t if no_euler(t) else 1)
                    w*=prod(local(c) for c in ch.get(p,()) if s%c==0);best=min(best,w)
                e+=2
            return best
        # D has no q by exterior Euler; S is the only new possible overlap.
        tail=ext*Q if no_euler(S) else max(ext,Q)
        lower=xx*tail*prod(local(p) for p in roots);assert lower>=int(C['lower'])>B,(k,log10(lower))
        taken.append((lower,k))
    worst=min(taken);print('CLOSED h=40; i=30..39; alpha=1; satellite tail=90; exact exponents:',len(taken),'forest +',len(reject),'conflict; worst k',worst[1],'log10',round(log10(worst[0]),6))
    return worst
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    data=(H/'Certificate40.json').read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(data).hexdigest()=='b9dc0351eddce6ee273eae1530b4a6a621dbfa0e07a581d4c5f7dece31b4ca57'
    verify(json.loads(data))
