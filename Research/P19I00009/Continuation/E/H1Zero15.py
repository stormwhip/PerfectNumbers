"""Frozen L65536 three-axis named market: 16 exact leaves down to 15."""
from pathlib import Path
import argparse
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1Zero16 import run as parent
from H1ZeroScaledPrice import evaluate

FLOORS=(2422,2395,2383,2391,2331,2315,2329,2287,2258,2230,2231,2206,2177,2161,2137,2123)


def run(check=False):
    assert __debug__
    old=parent()['remaining']; assert old==list(range(2,34,2))
    left=list(range(2,32,2)); closed=[32]
    if check:
        z=evaluate(65536,list(reversed(old)),True)
        assert z['scope']==[18,1,0] and z['complete'] and set(old)<=set(z['parent'])
        assert z['diagnostic']==dict(complete=True,terms=2117,windows=2068)
        assert z['bases']==20 and z['rebates']==17
        assert [r['v5'] for r in z['rows'] if r['closed']]==closed
        assert tuple(r['v5'] for r in z['rows'])==tuple(reversed(old))
        assert tuple(r['floor'] for r in z['rows'])==FLOORS
    return dict(scope=[18,1,0],axis='v5',parent=old,closed=closed,remaining=left)


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--check',action='store_true')
    print(json.dumps(run(a.parse_args().check),sort_keys=True,separators=(',',':')))
