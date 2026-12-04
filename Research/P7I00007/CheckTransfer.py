"""Second, bottom-up complete-exponent reconstruction of the transferred mass."""
import gzip
import json
from fractions import Fraction
from math import prod
from pathlib import Path
import sys

H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from CheckForest import packet, certifier, order_costs, P, B
from CheckWindows import main as certified_windows


def main():
    assert __debug__
    certified_windows(); loss=order_costs()
    g=packet(H/'Forest/Grown.json'); prove,_=certifier(g)
    hist=H.parent/'FlashOvernight2400/Keys7low/718/certs'; factors=packet(hist/'Residual718.json')['rows']
    ecpp=json.loads(gzip.decompress((hist/'ecpp718_subset.json.gz').read_bytes()))|packet(hist/'ecpp718_new.json')
    from CheckForest import elliptic, mr64
    def prime(p):
        if p>=2**64:
            for cert in ecpp[str(p)]:p=elliptic(p,cert)
        assert mr64(p)
    parent=dict(g['edges']);assert len(parent)==len(g['edges'])
    order=[419]
    for p in order:order.extend(c for c in parent if parent[c]==p)
    raw=packet(H/'Transfer.json');win=packet(H/'Windows.json')
    assert set(raw)==set(win)-{'58'}
    for key,rec in raw.items():
        h=int(key); x=7**18*P**h; d=419*sum(P**j for j in range(h+1)); qs={int(p) for p,k in factors[key]['factors']}
        assert all(d%p==0 for p in qs)
        for p in qs:prime(p)
        for p in order:prove(p)
        extras=qs-set(order);assert sorted(extras)==rec['extra']
        assert all(p<2*P**8-1 and p not in (7,P,19) and pow(p,247,P)!=1 for p in qs|set(order))
        prices={p:p*p for p in extras}
        for p in reversed(order):
            v=1;e=0;options=[]
            children=[c for c in parent if parent[c]==p and c not in qs]
            # Enumerate every possible even exponent until its naked power exceeds B.
            while True:
                e+=2; v*=p*p
                if v>B:break
                if pow(p,e+1,19* (p-1))==(1%(19*(p-1))):continue
                cost=v
                for c in children:
                    if pow(p,e+1,c*(p-1))==1:cost*=prices[c]
                options.append(cost)
            prices[p]=min(options,default=B+1)
        M=prod(prices[p] for p in qs); assert M==rec['M']
        got={}
        for i,aa in win[key]['windows'].items():
            a=2*P**int(i)-1;c=h-1-int(i)
            assert int(i)>=8
            for e in aa:
                if Fraction(x*M*a**e*P**(12*c),loss(h-1))<=B:got.setdefault(i,[]).append(e)
        assert got==rec['windows']; print('transfer',h,got)

if __name__=='__main__':main()
