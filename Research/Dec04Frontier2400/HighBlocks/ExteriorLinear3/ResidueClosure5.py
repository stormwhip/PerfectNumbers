"""Factorization-free CRT filters from the ordinary owner 3 exponent gap."""
from fractions import Fraction
from pathlib import Path
import argparse,json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from ResidueAbundance import mod_roots
from Tail import P,S,prime64

T=(59,61,67,71,79)
ROOTS={3:[0,2],13:[6],23:[7],37:[19],59:[18,27],61:[7],67:[41],71:[8,49],79:[35]}


def sigma(t,a):return (t**(a+1)-1)//(t-1)
def I(t,a):return Fraction(sigma(t,a),t**a)


def branch(r,m):
    if m!=5 or r%3!=2 or r%13==6:return 0  # exclude the already known mod39 case
    if r%23==7:return 23
    if r%37!=19:return 0
    return next((p for p in T if r%p in ROOTS[p]),0)


def proof():
    assert all(prime64(p) and mod_roots(p,5)==r for p,r in ROOTS.items())
    assert sigma(3,2)==13 and sigma(3,4)%11==0
    assert sigma(23,2)%7==0
    assert sigma(37,2)%7==0 and sigma(37,4)%11==0
    fixed=I(P,268)*I(S,102)*I(5,2)
    assert fixed*I(3,2)*I(13,2)>2
    assert fixed*I(3,6)*I(23,4)>Fraction(2009,1000)
    assert all(fixed*I(3,6)*I(37,6)*I(p,2)>2 for p in T)
    assert [r for r in range(69) if r%3==2 and r%23==7]==[53]
    return dict(primary_residue_mod69=53,secondary_allowed_roots={p:ROOTS[p] for p in T})


def main():
    assert __debug__
    parser=argparse.ArgumentParser();parser.add_argument('--count',action='store_true')
    out=proof()
    if parser.parse_args().count:
        from ResidueStrip4 import rows,mr_witness
        counts={p:[0,0] for p in (23,*T)}
        for r,q,m in rows(10**24,2*10**25):
            p=branch(r,m)
            if not p:continue
            counts[p][0]+=1
            counts[p][1]+=not any(mr_witness(q,a) for a in range(2,38))
        assert counts=={23:[89,26],59:[1,0],61:[0,0],67:[1,0],71:[2,1],79:[2,0]}
        out['new_disjoint_counts']=counts
    print(json.dumps(out,sort_keys=True))

if __name__=='__main__':main()
