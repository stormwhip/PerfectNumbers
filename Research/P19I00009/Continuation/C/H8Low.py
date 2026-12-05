"""Additional h8 primary heights six/eight under proved support exclusions."""
from argparse import ArgumentParser
from fractions import Fraction as F
from math import gcd,prod
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H8 import H,P8,PART
from Scope import S,SIG,VP,factors,init,prime,scope
from Axis import exact


def source(e):
    assert __debug__ and e in (6,8) and prime(P8) and SIG(S,H)%P8==0
    f=PART[e]
    assert all(prime(p) and SIG(P8,e)%p==0 for p in f)
    rows=scope(H)|{P8:e}; out=prod(SIG(p,a) for p,a in rows.items())
    own=(set(factors(H))|set(f))-rows.keys()
    assert all(prime(p) and out%p==0 for p in own)
    min_e=lambda p:minimum(p,VP(out,p),())
    A=lambda p,a:F(SIG(p,a),p**a)
    lower=prod(A(p,a) for p,a in rows.items())*prod(A(p,min_e(p)) for p in own)
    ban=(5,7)
    assert all(prime(p) and p not in own|rows.keys() and lower*A(p,1 if p%4==1 else 2)>2 for p in ban)
    return f,ban


def minimum(r,c,banned):
    modulus=prod(banned)
    return next(a for a in range(c,c+1000) if (a%2==0 or (r%4==1 and a%4==1)) and gcd(SIG(r,a),modulus)==1)


def six_extra():
    f,ban=source(6)
    rows=scope(H)|{P8:6}
    out=prod(SIG(p,a) for p,a in rows.items())
    assert VP(out,3)==2 and prime(3) and SIG(3,4)==11**2
    own=(set(factors(H))|set(f))-rows.keys()-{3}
    A=lambda p,a:F(SIG(p,a),p**a)
    lo=prod(A(p,a) for p,a in rows.items())*prod(A(p,minimum(p,VP(out,p),ban)) for p in own)
    assert prime(11) and 11 not in rows.keys()|own and lo*A(3,4)*A(11,2)>2
    high=ban+(11,)
    assert minimum(206803,VP(out,206803),high)==6
    a=exact(H,((P8,6),(3,2)),f,banned=ban)
    b=exact(H,((P8,6),(3,4)),f,banned=high)
    assert b['closed'] and b['reason']=='proved absent output prime'
    return dict(exact_two=a,exact_four=b,remaining_lower_bound=6,high_absent_bases=high,high_minimum_206803=6)


def run():
    init()
    out=[]
    for e in (6,8):
        f,ban=source(e)
        r=exact(H,((P8,e),),f,banned=ban)
        assert r['scope']==[18,H,P8,e]
        out.append(dict(scope=r['scope'],absent_bases=ban,cut=r,closed=r['closed']))
    return dict(scope=[18,H],cuts=out,primary_six_three=six_extra())


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--check',action='store_true')
    a=ap.parse_args()
    out=json.loads(json.dumps(run()))
    if a.check:assert out==json.loads((HERE/'H8LowReceipt.json').read_bytes())
    print(json.dumps(out,indent=2))
