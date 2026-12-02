"""Independent exact first-domain enumeration and stock V22 replay for (19,20)."""
import argparse
import json
from fractions import Fraction
from math import gcd, prod
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
R=HERE.parents[1]
sys.path[:0]=[str(R/'ProofTreeV22'),str(R/'Night2400')]
import Verify
from BigPrime import prime64, load_registry
from VerifyFibers import C, live

P,E=19,20
FACTORS=(3,127,701,70841,30640261,68443621)
AXIS=68443621
B=10**2400


def sigma(p,f):
    return (p**(f+1)-1)//(p-1)


def domain(q):
    assert q in FACTORS and all(prime64(p) for p in FACTORS)
    a=sigma(P,E)
    assert a==prod(FACTORS)==39678305316298511426319801 and a%q**2
    f=1
    independent=[]
    stock=[]
    parent=C.State([(P,E)])
    while P**E*(a//q)*q**f<=B:
        x=P**E*q**f
        t=a*sigma(q,f)
        o=t//(1+f%2)
        if (f%2==0 or q%4==f%4==1) and t<=2*x and o%P**(E+1) and o%q**(f+1) and x*(o//gcd(o,x))<=B:
            independent.append(f)
        if parent.possible(q,f,1) and live(C.State([(P,E),(q,f)])):
            stock.append(f)
        f+=1
    assert stock==independent
    return independent,f


def abundance_family(vals):
    # AXIS≡1 (mod 5), while ord_11(AXIS)=5. Thus 5|f+1
    # compels 5,11; 3 is already forced by the root output. Both
    # 3 and 11 are ordinary, and even Euler 5 needs exponent >=1.
    assert AXIS%5==1 and AXIS%11!=1 and pow(AXIS,5,11)==1
    assert all(prime64(q) for q in (3,5,11)) and 3 in FACTORS
    ratio=prod(Fraction(sigma(q,g),q**g) for q,g in ((19,20),(3,2),(5,1),(11,2)))
    assert ratio>2
    fs=[f for f in vals if (f+1)%5==0]
    assert len(fs)==23 and all(sigma(AXIS,f)%55==0 for f in fs)
    return fs,ratio


def seed(q,f):
    return f'V22SEED1\nbound 2400\nexact {P} {E}\nexact {q} {f}\n'


def main():
    assert __debug__
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--prepare',action='store_true')
    args=a.parse_args()
    vals,tail=domain(AXIS)
    assert tail==301 and vals==[f for f in range(1,151) if f%4!=3] and len(vals)==113
    if args.prepare:
        for f in vals:
            (HERE/'Work'/f'Q{AXIS}f{f}.seed').write_text(seed(AXIS,f),encoding='ascii')
        return
    registry=load_registry(HERE/'Registry.json')
    residue, ratio=abundance_family(vals)
    closed=[]
    for path in sorted((HERE/'Certificates').glob('*.v22')):
        f=int(path.stem.split('f')[1]); assert path.stem==f'Q{AXIS}f{f}' and f in vals and f not in closed
        result=Verify.verify_summary(seed(AXIS,f),path.read_text(encoding='ascii'),registry=registry,collect_open=False)
        assert result.proved and not result.open_leaves
        closed.append(f)
        print(json.dumps({'f':f,'closed_leaves':result.closed_leaves,'operators':result.operators}),flush=True)
    assert sorted(closed)==[4,9,13,14,24,29,34,41,44,49,54,64,65,69,74,84,89,92,94,97,104,109,114,
                            124,125,129,132,133,134,137,140,141,142,144,145,146,148,149,150]
    assert set(residue)<=set(closed)  # second proof of the same fibers, not additive
    print(json.dumps({'key':[P,E],'factorization':FACTORS,'pivot':AXIS,'domain':vals,'tail':tail,
                      'closed':sorted(closed),'open':sorted(set(vals)-set(closed)),
                      'independent_mod5_abundance_family':residue,'mod5_ratio':str(ratio)}),flush=True)


if __name__=='__main__': main()
