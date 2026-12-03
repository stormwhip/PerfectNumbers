"""Search-only cyclotomic factors and donor graph from frozen inputs."""
from functools import cache
import sys

from sympy import cyclotomic_poly, divisors, factorint, isprime
from Replay import HERE, AXES
sys.path.insert(0,str(HERE.parent/'LowKeys'))
from Donors import donors, bank_factors, C


@cache
def exact_block(q,d):
    n=int(cyclotomic_poly(d,q))
    if n.bit_length()>1010: return set()
    try:
        return {int(p) for p in factorint(n,limit=12000,use_ecm=False) if isprime(p)}
    except (ValueError,OverflowError):
        return set()


def main():
    sys.set_int_max_str_digits(0)
    _,adj,_=donors()
    q,*heights=map(int,sys.argv[1:]); assert q in AXES
    for f in heights:
        found=set(bank_factors(q,f))|set(AXES)
        for d in divisors(f+1):
            if d>1: found|=exact_block(q,d)
        wave=found|{p for z in found for p in adj.get(z,())}
        wave|={p for z in wave for p in adj.get(z,())}
        hints=sorted(p for p in wave if 75000<p<2**64 and C.pc.prime64(p))
        large=sorted(p for p in found if p>=2**64 and len(str(p))<=250)
        stem=HERE/'Work'/f'Q{q}F{f}'
        stem.with_suffix('.hints').write_text(''.join(f'{p}\n' for p in hints),encoding='ascii')
        stem.with_suffix('.allow').write_text(''.join(f'{p}\n' for p in large),encoding='ascii')
        print(q,f,len(hints),[len(str(p)) for p in large],flush=True)


if __name__=='__main__':main()
