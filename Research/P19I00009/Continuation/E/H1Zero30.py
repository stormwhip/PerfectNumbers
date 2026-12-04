"""Frozen exact L125 envelope: all even v5 from 62 through 130 excluded."""
from pathlib import Path
import argparse
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1ZeroScaledPrice import evaluate
from H1Zero65 import run as parent


def run(check=False):
    assert __debug__
    old=parent()['remaining']; assert old==list(range(2,132,2))
    closed=list(range(62,132,2)); left=list(range(2,62,2))
    if check:
        z=evaluate(125)
        assert z['scope']==[18,1,0] and z['parent']==old and z['remaining']==left and z['complete']
        assert z['diagnostic']==dict(complete=True,terms=2068,windows=2067)
        assert z['bases']==8 and z['rebates']==5
        assert [r['v5'] for r in z['rows'] if r['closed']]==closed
        assert [next(r['floor'] for r in z['rows'] if r['v5']==e) for e in (60,62)]==[2397,2404]
    return dict(scope=[18,1,0],axis='v5',parent=old,closed=closed,remaining=left)


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--check',action='store_true')
    print(json.dumps(run(a.parse_args().check),sort_keys=True,separators=(',',':')))
