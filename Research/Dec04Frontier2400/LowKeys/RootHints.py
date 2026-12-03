"""Discovery-only: compile direct-row candidate allowlists and MR64 factor hints."""
import argparse
from pathlib import Path
from Donors import HERE, compute_factors, donors
from Prepare import Q19, Q7


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('p', type=int, choices=(7,19))
    a.add_argument('h', type=int, nargs='+')
    a.add_argument('--limit', type=int, default=10000)
    args = a.parse_args()
    _, adj, _ = donors()
    q = {7: Q7, 19: Q19}[args.p]
    for f in args.h:
        d = HERE / 'Work' / f'P{args.p}f{f}'
        roots = set(compute_factors(q, f, args.limit)) | {419 if args.p == 7 else Q19}
        big = sorted(x for x in roots if x >= 2**64)
        d.with_suffix('.allow').write_text(''.join(f'{x}\n' for x in big), encoding='ascii')
        hints = {x for x in roots if 75000 < x < 2**64}
        seen = set(roots)
        wave = set(roots)
        for _ in range(2):
            wave = {x for y in wave for x in adj.get(y, ()) if x not in seen}
            seen |= wave
            hints.update(x for x in wave if 75000 < x < 2**64)
        hpath = d.with_suffix('.hints')
        if hpath.exists():
            hints.update(map(int,hpath.read_text().split()))
        hpath.write_text(''.join(f'{x}\n' for x in sorted(hints)), encoding='ascii')
        print(args.p, f, sorted(roots), len(hints), flush=True)


if __name__ == '__main__':
    import sys
    sys.set_int_max_str_digits(0)
    main()
