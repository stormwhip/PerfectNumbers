"""Bounded exact near-frontier five-axis follow-up; no repetition of archived pricing."""
from pathlib import Path
import argparse
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1ZeroFiveAxisReplay import cover, price

ROWS=((140,2413,True),(138,2404,True),(142,2412,True),(136,2439,True),(144,2453,True),
      (134,2534,True),(146,2474,True),(132,2467,True),(148,2425,True),(130,2394,False),
      (150,2466,True),(128,2387,False),(152,2510,True),(126,2379,False),(154,2490,True))


def run(check=False):
    assert __debug__
    old=cover()['remaining']; assert len(old)==172
    targets=tuple(sorted(old,key=lambda e:(abs(e-140),e))[:15]); assert targets==tuple(e for e,_,_ in ROWS)
    if check:
        z=price(targets)
        assert z['scope']==[18,1,0] and z['prior']==182 and z['work']==3757 and z['rebate_bases']==8
        assert tuple((r['v5'],r['floor'],r['closed']) for r in z['rows'])==ROWS
    cut=sorted(e for e,_,b in ROWS if b)
    left=sorted(set(old)-set(cut)); assert len(left)==160 and len(cut)==12
    return dict(scope=[18,1,0],axis='v5',parent=old,selected=sorted(targets),closed=cut,
                tested_open=sorted(e for e,_,b in ROWS if not b),remaining=left)


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--check',action='store_true')
    z=run(a.parse_args().check)
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
