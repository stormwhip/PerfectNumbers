"""Canonical (19,4), two alternative exact first-fiber partitions; never add them."""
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
from BigPrime import load_registry,prime64
from VerifyFibers import C,live

P,E=19,4
AXES=(911,151)
B=10**2400
A=137561
EXPECTED={911:(404,809),151:(548,1098)}
MODAL={911:{5:5,7:7,11:5,13:13,47:23},151:{3:3,5:5,7:3,23:11}}


def sigma(p,f): return (p**(f+1)-1)//(p-1)


def domain(q):
    assert q in AXES and all(prime64(p) for p in AXES+(P,))
    assert A==sigma(P,E)==prod(AXES)
    f=1
    vals=[]
    parent=C.State([(P,E)])
    while P**E*(A//q)*q**f<=B:
        x=P**E*q**f
        t=A*sigma(q,f)
        o=t//(1+f%2)
        # Both axes are 3 mod 4, so no Euler exception here.
        assert q%4==3
        ok=f%2==0 and t<=2*x and o%P**(E+1) and o%q**(f+1) and x*(o//gcd(o,x))<=B
        assert bool(ok)==(parent.possible(q,f,1) and live(C.State([(P,E),(q,f)])))
        if ok: vals.append(f)
        f+=1
    high,tail=EXPECTED[q]
    assert f==tail and vals==list(range(2,high+1,2))
    return vals,f


def seed(q,f): return f'V22SEED1\nbound 2400\nexact {P} {E}\nexact {q} {f}\n'


def modes(q,vals):
    for p,k in MODAL[q].items():
        assert prime64(p)
        order=next(j for j in range(1,p) if pow(q,j,p)==1)
        assert k==(p if order==1 else order)
        assert all((sigma(q,f)%p==0)==((f+1)%k==0) for f in vals)
    # The sole possible Euler reduction among 3,5,7 is 5^1.
    ratio=prod(Fraction(sigma(p,e),p**e) for p,e in ((19,4),(151,2),(911,2),(3,2),(5,1),(7,2)))
    assert ratio>2
    family=[] if q==911 else [f for f in vals if (f+1)%15==0]
    assert q==911 or len(family)==18
    return family,ratio


def main():
    assert __debug__
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepare',action='store_true')
    args=parser.parse_args()
    reg=load_registry(HERE/'Registry.json') if (HERE/'Registry.json').exists() else None
    for q in AXES:
        vals,tail=domain(q)
        family,ratio=modes(q,vals)
        tops=vals[-40:]
        if args.prepare:
            for f in sorted(set(tops)|set(family)):
                (HERE/'Work'/f'Q{q}F{f}.seed').write_text(seed(q,f),encoding='ascii')
            continue
        proved=[]
        for path in sorted((HERE/'Certificates').glob(f'Q{q}F*.v22')):
            f=int(path.stem.split('F')[1]); assert path.stem==f'Q{q}F{f}' and f in vals and f not in proved
            result=Verify.verify_summary(seed(q,f),path.read_text(encoding='ascii'),registry=reg,collect_open=False)
            assert result.proved and not result.open_leaves
            proved.append(f)
            print(json.dumps({'q':q,'f':f,'closed_leaves':result.closed_leaves,'operators':result.operators}),flush=True)
        assert set(family)<=set(proved)
        assert len(proved)=={911:29,151:52}[q]
        assert set(proved)<=set(tops)|set(family)
        union=set(proved)|set(family)
        print(json.dumps({'key':[P,E],'pivot':q,'factorization':AXES,'raw_tail':tail,'domain_count':len(vals),
                          'upper_40':tops,'stock_closed':sorted(proved),'modal_closed':family,
                          'modal_ratio':str(ratio) if family else None,
                          'closed':sorted(union),'open':sorted(set(vals)-union)}),flush=True)


if __name__=='__main__':main()
