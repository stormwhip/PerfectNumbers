"""Cold replay the finite disjuncts of the (31,268) exponent-five cover.

Inherits the cited first-fiber reduction, 1/8 reserve, ordinary bank,
small-base premium, and the analytic historical non-origin cutoffs.
"""
import argparse
from pathlib import Path
import subprocess
import sys
from time import monotonic

ROOT=Path(__file__).resolve().parents[2]
H='Research/Dec02Frontier2400/'
D='Research/Dec04Frontier2400/'
P='Research/ExactPricing2400/'

PACKETS=[
    (H+'VerifyReserve8Five.py',),
    *((H+f'VerifyAxisFive{x}.py',) for x in ('Outer','Middle','Low','Last')),
    (D+'FifthCensus.py',),
    (H+'VerifyOrigin05Small.py',),
    (H+'VerifyOrigin05Small.py','--near'),
    (D+'NearOrigin31.py',D+'NearOrigin31.json.gz'),
    (D+'NearOriginForest.py',),
    (D+'NearOriginMultiplicity.py',),
    (D+'NearOriginAbundance.py',),
    (P+'NearPilot/Replay.py',),
    (P+'OuterBand/VerifyBand.py','--complete'),
    (P+'OuterPositive/Verify.py','--dual-tail'),
    (D+'HighBlocks/InternalFifth/Verify.py',),
]


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--components',action='store_true',help='list only the finite checks and exit')
    a=ap.parse_args(); start=monotonic()
    for args in PACKETS:
        cmd=[sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',*args]
        if a.components:
            print(' '.join(args))
            continue
        print('START',' '.join(args),flush=True)
        subprocess.run(cmd,cwd=ROOT,check=True)
    if not a.components:
        print(f'PASS all {len(PACKETS)} finite packet invocations in {monotonic()-start:.3f}s; inherited lemmas remain separate')


if __name__=='__main__':
    main()
