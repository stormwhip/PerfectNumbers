"""Discovery only: gather frozen donor hints and affordable exact row factor labels."""
from pathlib import Path
import sys
from functools import cache

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Replay import T, SECOND, cases, load_registry
sys.path.insert(0,str(HERE.parent/'LowKeys'))
from Donors import compute_factors, bank_factors, donors, C


@cache
def row(z,h):
    try: return set(compute_factors(z,h,3000))
    except (OverflowError,ValueError): return set(bank_factors(z,h))


def main():
    _,_,_,rest=cases(load_registry(HERE/'Registry.json'))
    _,edges,_=donors()
    for f,h in [(f,None) for f in SECOND]+sorted(rest,key=lambda x:(x[0]!=2,x[0],-x[1])):
        p=HERE/'Work'/(f'F{f}' if h is None else f'F{f}_{h}')
        z=SECOND[f]
        facts = row(T,f) | {T,SECOND[2],z}
        if h is not None:
            facts|=row(z,h)
        wave = facts | {q for a in facts for q in edges.get(a,())}
        hints=sorted(q for q in wave if 75000<q<2**64 and C.pc.prime64(q))
        large=sorted(q for q in facts if q>=2**64 and len(str(q))<=350)
        p.with_suffix('.allow').write_text(''.join(f'{q}\n' for q in large),encoding='ascii')
        p.with_suffix('.hints').write_text(''.join(f'{q}\n' for q in hints),encoding='ascii')
        print(p.name,len(hints),[len(str(q)) for q in large],flush=True)


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    main()
