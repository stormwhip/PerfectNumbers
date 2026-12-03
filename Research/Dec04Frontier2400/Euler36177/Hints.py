"""Search-only donor and partial cyclotomic factor discovery."""
from functools import cache
import sys
from sympy import cyclotomic_poly,divisors,factorint,isprime
from Replay import HERE,P,history,target,label
sys.path.insert(0,str(HERE.parent/'LowKeys'))
from Donors import donors,bank_factors,C


@cache
def block(q,d):
    n=int(cyclotomic_poly(d,q))
    if n.bit_length()>1010:return set()
    try:return {int(p) for p in factorint(n,limit=40000,use_ecm=False) if isprime(p)}
    except (ValueError,OverflowError):return set()


def main():
    sys.set_int_max_str_digits(0)
    _,adj,_=donors()
    scope=set(sys.argv[1:]); choices=target(history())
    assert scope<={label(*c) for c in choices}
    if not scope: scope={label(*c) for c in choices if c!=(102,177,5)}
    for h,a,q in sorted(choices):
        if label(h,a,q) not in scope: continue
        found={3,1093,P,q}
        for z,e in ((3,6),(1093,2),(P,h),(q,a)):
            found|=set(bank_factors(z,e))
            for d in divisors(e+1):
                if d>1:found|=block(z,d)
        wave=found|{p for z in found for p in adj.get(z,())}
        wave|={p for z in wave for p in adj.get(z,())}
        hints=sorted(p for p in wave if 75000<p<2**64 and C.pc.prime64(p))
        large=sorted(p for p in found if p>=2**64 and len(str(p))<=305)
        stem=HERE/'Work'/label(h,a,q)
        stem.with_suffix('.hints').write_text(''.join(f'{p}\n' for p in hints),encoding='ascii')
        stem.with_suffix('.allow').write_text(''.join(f'{p}\n' for p in large),encoding='ascii')
        print(stem.name,len(hints),[len(str(p)) for p in large],flush=True)


if __name__=='__main__':main()
