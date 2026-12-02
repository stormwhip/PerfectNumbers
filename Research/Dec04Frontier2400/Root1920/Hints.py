"""Discovery: harvest frozen donor and exact cyclotomic factor hints for this key."""
import argparse
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'LowKeys'))
from Donors import compute_factors, donors, C, bank_factors
AXIS=68443621
FACTORS={3,127,701,70841,30640261,68443621}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('f',type=int,nargs='+')
    args=p.parse_args()
    _,adj,_=donors()
    for f in args.f:
        out=HERE/'Work'/f'Q{AXIS}f{f}'
        try:
            found=set(compute_factors(AXIS,f,5000))|FACTORS
        except (ValueError, OverflowError):
            found=set(bank_factors(AXIS,f))|FACTORS  # search hints only; V22 rechecks labels
        wave=found|{q for z in found for q in adj.get(z,())}
        wave|={q for z in wave for q in adj.get(z,())}
        hints={q for q in wave if 75000<q<2**64 and C.pc.prime64(q)}
        ls=sorted(q for q in found if 2**64<=q and len(str(q))<=330)
        out.with_suffix('.hints').write_text(''.join(f'{q}\n' for q in sorted(hints)),encoding='ascii')
        out.with_suffix('.allow').write_text(''.join(f'{q}\n' for q in ls),encoding='ascii')
        print(f,len(found),len(hints),[len(str(q)) for q in ls],flush=True)


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    main()
