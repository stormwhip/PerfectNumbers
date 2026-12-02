"""Exact directed-log reporting of unchanged-bank and improved near prices."""
import gzip,json
from pathlib import Path
import sys

H=Path(__file__).resolve().parent
sys.path[:0] = [str(H),str(H.parent)]
from Replay import n,residual,old_cost
from Pricing import logn


def bracket(q,coords,w):
    num,den=n.mass(*coords)
    lo=logn(num)[0]+200*logn(q)[0]-logn(den)[1]+2*(logn(w.numerator)[0]-logn(w.denominator)[1])
    hi=logn(num)[1]+200*logn(q)[1]-logn(den)[0]+2*(logn(w.numerator)[1]-logn(w.denominator)[0])
    a,b=logn(10)
    u=10**6
    lc=lo*u//(40*(b if lo>=0 else a)) + 2400*u
    hc=-((-hi*u)//(40*(a if hi>=0 else b))) + 2400*u
    return lc,hc


def emit(v):
    return '['+','.join(f'{t//10**6}.{t%10**6:06d}' for t in v)+']'


def report():
    from fractions import Fraction
    s=residual()
    d=json.loads(gzip.decompress((H/'Forest.json.gz').read_bytes()))
    for label,pp in d.items():
        scores=[]
        for q,tree in pp.items():
            q=int(q); c=s[q]
            weight=old_cost(q,tree)
            bounds=bracket(q,c,weight)
            scores.append((bounds,q))
            if q in (7077449,321413):
                direct=old_cost(q,[[r[0],0,{}] for r in tree])
                print(q,c,'reserve-only',emit(bracket(q,c,Fraction(1))),
                        'full direct',emit(bracket(q,c,direct)),'certificate',emit(bounds),flush=True)
        b,q=min(scores)
        print(label,'minimum-at-six-decimal-resolution',q,emit(b))


if __name__=='__main__':
    report()
