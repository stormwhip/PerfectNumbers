"""Exact small-owner overabundance for the h=4, cofactor 5 family."""
from fractions import Fraction
from math import gcd
from pathlib import Path
import argparse,json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Cofactor import BAN,pock
from Tail import P,S,D,X,W,phi,prime64


def mod_roots(p,m):
    return [r for r in range(p) if (sum(r**j for j in range(5))+m)%p==0]


def abundant_class(r,h,m):
    return h==4 and m==5 and r%39==32


def proof():
    # 5 never equals r in the residue class, and divides the emitter output.
    assert mod_roots(3,5)==[0,2] and mod_roots(13,5)==[6]
    assert [r for r in range(39) if r%3==2 and r%13==6]==[32]
    f=lambda t,a:Fraction((t**(a+1)-1)//(t-1),t**a)
    assert f(P,268)*f(S,102)*f(3,2)*f(5,2)*f(13,2)>Fraction(501,250)
    r,q=1542521,1132282038905548962025841
    assert prime64(r) and gcd(r,BAN)==1 and r not in (3,5,13)
    pock(q,(995029116353,368857))
    assert 10**24<=q<2*10**25 and q*r**4<=W and q%4==1 and phi(5,r)==5*q
    assert gcd(phi(5,r)*(q+1),BAN)==gcd(q,D*X)==1
    assert abundant_class(r,4,5) and (q+1)%39==0
    return dict(excluded_residue_mod39=32,certified_relaxed_prime_pair=[r,q])


def main():
    assert __debug__
    parser=argparse.ArgumentParser();parser.add_argument('--count',action='store_true')
    out=proof()
    if parser.parse_args().count:
        from ResidueStrip4 import rows,mr_witness
        n=k=0
        for r,q,m in rows(10**24,2*10**25):
            if not abundant_class(r,4,m):continue
            n+=1
            k+=not any(mr_witness(q,a) for a in range(2,38))
        assert (n,k)==(158,44)
        out.update(scoped_removed=n,strong_test_passes_removed=k)
    print(json.dumps(out,sort_keys=True))

if __name__=='__main__':main()
