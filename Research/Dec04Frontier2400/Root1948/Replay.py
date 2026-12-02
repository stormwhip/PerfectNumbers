"""Offline exact first-domain enumeration and stock V22 replay for (19,48)."""
import argparse
import json
from math import gcd, prod
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
R=HERE.parents[1]
sys.path[:0]=[str(R/'ProofTreeV22'),str(R/'Night2400')]
import Verify
from BigPrime import load_registry
from VerifyFibers import C,live
P,E=19,48
AXIS=59406262713432872236099181572519757
FACTORS=(701,70841,167291881,51326794793,AXIS)
B=10**2400


def sigma(p,f): return (p**(f+1)-1)//(p-1)


def domain(q):
    assert q==AXIS
    a=sigma(P,E)
    assert a==prod(FACTORS)==25331093712298112358608298832383661441230243456757362776197921 and a%q**2
    f=1
    independent=[]
    parent=C.State([(P,E)])
    while P**E*(a//q)*q**f<=B:
        x=P**E*q**f
        t=a*sigma(q,f)
        o=t//(1+f%2)
        ok=(f%2==0 or q%4==f%4==1) and t<=2*x and o%P**(E+1) and o%q**(f+1) and x*(o//gcd(o,x))<=B
        assert bool(ok)==(parent.possible(q,f,1) and live(C.State([(P,E),(q,f)])))
        if ok: independent.append(f)
        f+=1
    assert f==67 and independent==[h for h in range(1,34) if h%4!=3] and len(independent)==25
    return independent,f


def seed(q,f): return f'V22SEED1\nbound 2400\nexact {P} {E}\nexact {q} {f}\n'


def main():
    assert __debug__
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--prepare',action='store_true')
    args=a.parse_args()
    vals,tail=domain(AXIS)
    reg=load_registry(HERE/'Registry.json')
    assert all(reg(q) for q in FACTORS)
    if args.prepare:
        w=HERE/'Work'
        (w/'axis.allow').write_text(f'{AXIS}\n',encoding='ascii')
        (w/'base.hints').write_text(''.join(f'{q}\n' for q in FACTORS[:-1] if q>75000),encoding='ascii')
        for f in vals: (w/f'F{f}.seed').write_text(seed(AXIS,f),encoding='ascii')
        return
    closed=[]
    for path in sorted((HERE/'Certificates').glob('F*.v22')):
        f=int(path.stem[1:]); assert path.stem==f'F{f}' and f in vals and f not in closed
        result=Verify.verify_summary(seed(AXIS,f),path.read_text(encoding='ascii'),registry=reg,collect_open=False)
        assert result.proved and not result.open_leaves
        closed.append(f)
        print(json.dumps({'f':f,'closed_leaves':result.closed_leaves,'operators':result.operators}),flush=True)
    assert sorted(closed)==[26,29,32,33]
    print(json.dumps({'key':[P,E],'factorization':FACTORS,'pivot':AXIS,'domain':vals,'tail':tail,
                      'closed':sorted(closed),'open':sorted(set(vals)-set(closed))}),flush=True)


if __name__=='__main__':main()
