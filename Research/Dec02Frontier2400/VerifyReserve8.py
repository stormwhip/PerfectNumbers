"""Replay the stronger 1/8 reserve using the exact frozen capacity verifier."""
import argparse,json,sys
from pathlib import Path
H=Path(__file__).resolve().parent
F=H.parent/'GeminiMorning2400/Key31x268'
sys.path.insert(0,str(F))
import Verify31x268 as v
sys.path.insert(0,str(v.FROZEN_TH))
import ReserveGrid


def main():
    if not __debug__:raise SystemExit('Assertions must be enabled')
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--workers',type=int,default=5);p.add_argument('--consequences-only',action='store_true');a=p.parse_args()
    d=json.loads((H/'Reserve8Coverage.json').read_bytes())
    if not a.consequences_only:
        c=v.verify_capacity(8,workers=a.workers);c.pop('seconds');assert c==d['capacity']
    axis=v.exact_axis_reserve(8)
    assert axis==d['axis']
    assert v.exact_alpha_tail(8)==d['origin_raw']
    grid=ReserveGrid.run(8,18)['remaining_by_alpha']
    assert {a:r for a,r in grid.items() if r}==d['dual_positive_high_alpha']
    print('PASS',('consequences conditional on' if a.consequences_only else 'capacity and consequences for'),'reserve 1/8',flush=True)

if __name__=='__main__':main()
