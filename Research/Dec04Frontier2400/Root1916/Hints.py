"""Discovery only: harvest direct-row cyclotomic factors and frozen donor hints."""
import argparse
from functools import cache
from pathlib import Path
import sys
import json

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
sys.path.insert(0,str(HERE.parent/'LowKeys'))
from Donors import compute_factors, donors, C


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('q',type=int)
    a.add_argument('h',type=int,nargs='+')
    a.add_argument('--limit',type=int,default=3000)
    args = a.parse_args()
    _,adj,_ = donors()
    for f in args.h:
        d = HERE/'Work'/f'Q{args.q}f{f}'
        roots = set(compute_factors(args.q,f,args.limit)) | {3044803,99995282631947}
        waves = [roots]
        for _ in range(2):
            waves.append({r for q in waves[-1] for r in adj.get(q,())})
        hints = {p for row in waves for p in row if 75000 < p < 2**64 and C.pc.prime64(p)}
        big = {p for p in roots if p>=2**64}
        d.with_suffix('.allow').write_text(''.join(f'{x}\n' for x in sorted(big)),encoding='ascii')
        d.with_suffix('.hints').write_text(''.join(f'{x}\n' for x in sorted(hints)),encoding='ascii')
        print(args.q,f,'roots=',len(roots),'hints=',len(hints),'big=',sorted(big),flush=True)


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    main()
