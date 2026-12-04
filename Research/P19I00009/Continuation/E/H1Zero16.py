"""Exact L16384 named-market near-edge cut on the frozen 17-leaf parent."""
from pathlib import Path
import argparse
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1Zero17 import run as parent
from H1ZeroScaledPrice import evaluate

FLOORS=(2424,2397,2374,2364,2375,2317,2303,2320,2280,2252,2228,2230,2206,2177,2161,2137,2123)


def run(check=False):
    assert __debug__
    old=parent()['remaining']; assert old==list(range(2,36,2))
    left=list(range(2,34,2)); closed=[34]
    if check:
        z=evaluate(16384,list(reversed(old)),True)
        assert z['scope']==[18,1,0] and z['complete'] and set(old)<=set(z['parent'])
        assert z['diagnostic']==dict(complete=True,terms=2091,windows=2067)
        assert z['bases']==13 and z['rebates']==10
        assert [r['v5'] for r in z['rows'] if r['closed']]==closed
        assert tuple(r['v5'] for r in z['rows'])==tuple(reversed(old))
        assert tuple(r['floor'] for r in z['rows'])==FLOORS
    return dict(scope=[18,1,0],axis='v5',parent=old,closed=closed,remaining=left)


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--check',action='store_true')
    print(json.dumps(run(a.parse_args().check),sort_keys=True,separators=(',',':')))
