"""Exactly one new high ordinary base in A/B: charge all other rows as exact squares."""
import sys,json
from collections import defaultdict,deque
from fractions import Fraction as F
from pathlib import Path
from math import gcd,prod,isqrt
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));from Internal import get,B
sys.path.insert(0,str(HERE.parents[1]/'D'/'H4'));from DeepSieve import install,graph,proven,sm
sys.path.insert(0,str(HERE.parents[2]/'AstraFinalAfternoon2400'/'Overnight312'));from Candidates import build_table,Chains
ban={7,11,13,19,31};T=30000;Sq=lambda x:F(x*x+x+1,x*x)

def run(h):
    p,X,D=get(h);q=797161;pr=install(); fixed={3,p,q}; rev=defaultdict(set)
    for z,ys in graph.items():
        if z in fixed|ban:continue
        for v in ys:
            if v in fixed:continue
            rev[v].add(z)
    # The source graph was root31-specific: restore edges to barred 31 and now-to-13;
    # allow no expectation that a missing graph edge is absent mathematically.
    for z in set(graph)|sm:
        if z in fixed|ban:continue
        for u in ban:
            if (z*z+z+1)%u==0:rev[u].add(z)
    S=build_table(1200,(3,p),set(Chains.main()['nodes401']))['S']; live=[]; pairlive=[]
    assert len(S)==257 and all(D%z for z in S)
    F0=F((3**13-1)//2,3**12)*F(q+1,q)*F(D,p**h)
    for z in sorted(S):
        # negative z cannot be emitted by squares, fixed rows, or itself.
        if z%3!=1:continue
        forb=set(ban)|{q};Q=deque(forb)
        while Q:
            for y in rev[Q.popleft()]:
                if y!=z and y not in forb:forb.add(y);Q.append(y)
        # upward includes at most 12 positive squares, each emits 3. Internal rows >T (direct gcd).
        L=sorted(sm-fixed-forb-{z});G=F0*F(z,z-1);cost=X*D*z**4;l=0
        for x in L+[T+1]*500:
            if x%3==1 and x<=T:
                if l>=12:continue
                l+=1
            assert x>T or D%x
            if cost*x*x>B:break
            cost*=x*x;G*=Sq(x)
        # Add rough inner square rows not budgeted through D; count <= number of bits of X-residue divided by 2log2(T).
        n=0;u=X
        while u*(T+1)**2<=B:u*=(T+1)**2;n+=1
        G*=Sq(T+1)**n
        if G<2:continue
        live.append(z)
        e=2
        while True:
            e+=2;power=z**e
            if X*D*power>B:break
            S1=(power*z-1)//(z-1)
            if gcd(S1,prod(ban)*q)>1:continue
            if any(S1%v==0 for v in sorted(forb) if v<100000):continue
            W=S1
            for u in (3,p):
                while W%u==0:W//=u
            if X*D*W*power>B:continue
            pairlive.append((z,e))
    print('one-high h',h,'live z',live,'remaining pairs',len(pairlive),'bases',sorted(set(z for z,e in pairlive)),flush=True)
    assert not live and not pairlive
    return pairlive
if __name__=='__main__':
    for h in (102,108):run(h)
