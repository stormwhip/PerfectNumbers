"""Search-only donor and exact cyclotomic factors for the pinned complement."""
from functools import cache
import sys
from sympy import cyclotomic_poly,divisors,factorint,isprime
from Replay import HERE,AXIS,domain,history
sys.path.insert(0,str(HERE.parent/'LowKeys'))
from Donors import donors,bank_factors,C


@cache
def block(d):
    n=int(cyclotomic_poly(d,AXIS))
    if n.bit_length()>1010: return set()
    try:
        return {int(p) for p in factorint(n,limit=22000,use_ecm=False) if isprime(p)}
    except (ValueError,OverflowError):
        return set()


def main():
    sys.set_int_max_str_digits(0)
    _,adj,_=donors()
    fs=list(map(int,sys.argv[1:])); assert set(fs)<=history(domain(AXIS)[0])[1]
    for f in fs:
        found=set(bank_factors(AXIS,f))|{AXIS}
        for d in divisors(f+1):
            if d>1: found|=block(d)
        wave=found|{p for z in found for p in adj.get(z,())}
        wave|={p for z in wave for p in adj.get(z,())}
        hints=sorted(p for p in wave if 75000<p<2**64 and C.pc.prime64(p))
        large=sorted(p for p in found if p>=2**64 and len(str(p))<=250)
        stem=HERE/'Work'/f'F{f}'
        stem.with_suffix('.hints').write_text(''.join(f'{p}\n' for p in hints),encoding='ascii')
        stem.with_suffix('.allow').write_text(''.join(f'{p}\n' for p in large),encoding='ascii')
        print(f,len(hints),[len(str(p)) for p in large],flush=True)


if __name__=='__main__':main()
