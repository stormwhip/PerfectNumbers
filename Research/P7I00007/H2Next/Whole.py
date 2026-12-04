"""Isolated cold replay of full h=2. Input is only Whole.json.gz. No SymPy, factoring, WSL or discovery imports."""
import gzip,json,sys,hashlib
from pathlib import Path
from math import prod,log10,gcd
from fractions import Fraction
from functools import cache
from types import SimpleNamespace
H=Path(__file__).resolve().parent;R=H.parents[1]
sys.path.insert(0,str(R/'ProofTreeV22'));from BigPrime import certify_ecpp,prime64
sys.path.insert(0,str(R/'Nov25/Compose'));import Compose
sys.path.insert(0,str(H))
from Exhaustive import replay
B=10**2400

def main():
    assert __debug__;raw=(H/'Whole.json.gz').read_bytes();packet=json.loads(gzip.decompress(raw));print('SHA256',hashlib.sha256(raw).hexdigest(),flush=True)
    @cache
    def prime(q):return prime64(q) if q<2**64 else certify_ecpp(q,packet['ecpp'][str(q)])
    def sigma(q,e):return (q**(e+1)-1)//(q-1)
    P,r=divmod(sigma(7,18),419);assert r==0 and prime(P) and prime64(7) and prime64(19)
    X=7**18*P**2;D=419*sigma(P,2);assert gcd(X,D)==1
    fac=(31,199,229,373,419,8263,4721697244987);assert all(prime(q) for q in fac) and prod(fac)==D
    def ab(q,e):return Fraction(sigma(q,e),q**e)
    I=ab(7,18)*ab(P,2)*prod(ab(q,1 if q%4==1 else 2) for q in fac)
    assert ab(3,2)*ab(5,1)*ab(7,18)>2 and 11 not in fac and 13 not in fac and sigma(3,2)==13 and ab(3,4)*ab(11,2)*I>2 and ab(3,2)*ab(11,2)*ab(13,1)*I>2
    cases={'in':((3,13),(5,11)), 'out':((3,),(5,11,13)), '5':((5,),(3,)), 'neither':((),(3,5))};assert set(cases)==set(packet['branches'])
    for tag,(pre,bad) in cases.items():
        k,o,h=packet['branches'][tag];s=Compose.State([(7,18),(P,2)],present=pre,absent=bad)
        assert not s.conflict and s.D==D and s.X==X and set(s.bad)=={19,*bad} and set(k)==set(fac)|set(pre)
        Compose.validate_forest(s,k,o,h,prime);v=Compose.Forest(s,k,o,h).lower()[0]
        # Additionally validate disjoint ownership/reachability and all vertex types independently.
        parent=dict(o);vertices=set(k)|set(parent);assert len(parent)==len(o) and len(k)==len(set(k)) and not set(k)&set(parent)
        for z in vertices:
            assert type(z) is int and z not in {7,P,2,19,*bad} and prime(z)
            seen=set();a=z
            while a not in k:
                assert a not in seen;seen.add(a);a=parent[a]
        w=replay(SimpleNamespace(rows={7:18,P:2},X=X,D=D,bad=(19,*bad)),k,o)
        assert v>B and w>B;print('VERIFIED',tag,len(k),'roots',len(o),'edges',log10(v),flush=True)
    print('VERIFIED whole h=2')
if __name__=='__main__':main()
