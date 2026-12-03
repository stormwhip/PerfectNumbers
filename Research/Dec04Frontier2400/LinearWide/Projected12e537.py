"""Exact fractional linear coordinate overlay after the integer 538 cut."""
import argparse
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from functools import partial
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from Projected538 import scope, old, BANDS as BANDS538
from LowerShort import need, preconditions
from OrderProof import check

Q = 12 * 10**536
BANDS = ((8004, 250000, 30), (250001, 400000, 12))


def domains():
    m, live = scope()
    for lo, hi, n in BANDS538:
        previous, _ = old.rows_for(538, lo, hi, n, m, live)
        live.difference_update(previous)
    need(len(live) == 22253 and all(2*m[ij]-1 < Q for ij in live)
         and not old.positions(m, live, Q, 1, 8003), 'wrong prior scope or new short/size window')
    return m, live


def rows_for(lo, hi, n, m, live):
    todo = old.positions(m, live, Q, lo, hi)
    packet = json.loads((HERE / f'Projected12e537-{hi}.json').read_bytes())
    rows = packet['rows']
    need(packet['q'] == str(Q) and (packet['minimum'], packet['maximum']) == (lo, hi)
         and len(todo) == n and [tuple(r['ij']) for r in rows] == todo
         and all(r['status'] == 'excluded' and r['kmax'] == Q//(2*m[ij])
                 for ij,r in zip(todo,rows,strict=True)), 'incomplete fractional packet')
    return todo, rows


def main():
    need(__debug__, 'assertions required')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers', type=int, default=3, choices=range(1,9))
    parser.add_argument('--cpp-prefilter', type=Path)
    parser.add_argument('--union-only', action='store_true')
    args = parser.parse_args()
    preconditions(Q)
    m, live = domains()
    binary = None if args.cpp_prefilter is None else str(args.cpp_prefilter.resolve(strict=True))
    executor = ProcessPoolExecutor if binary is None else ThreadPoolExecutor
    new = set()
    for lo, hi, n in BANDS:
        todo, rows = rows_for(lo, hi, n, m, live)
        need(not new.intersection(todo), 'duplicate keys across fractional windows')
        if not args.union_only:
            with executor(max_workers=args.workers) as ex:
                need(rows == list(ex.map(partial(check, binary=binary, Q=Q), todo)), 'cold arithmetic differs')
        new.update(todo)
        print('SET' if args.union_only else 'PASS', lo, hi, n, sum(r['fermat_survivors'] for r in rows), flush=True)
    print(json.dumps(dict(previous=len(live), new=len(new), remaining=len(live-new)), sort_keys=True))


if __name__ == '__main__':
    main()
