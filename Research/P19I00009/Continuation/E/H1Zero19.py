"""Frozen L4096 scaled T/19/5 envelope, leaving exactly 19 even v5 labels."""
from pathlib import Path
import argparse
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1Zero30 import run as parent
from H1ZeroScaledPrice import evaluate


def run(check=False):
    assert __debug__
    old=parent()['remaining']; assert old==list(range(2,62,2))
    closed=list(range(40,62,2)); left=list(range(2,40,2))
    if check:
        # Replay the uniform certificate over all 65 as in the discovery;
        # its intersections with this inherited 30-set are the only claims.
        z=evaluate(4096)
        assert z['scope']==[18,1,0] and set(old)<=set(z['parent']) and z['remaining']==left and z['complete']
        assert z['diagnostic']==dict(complete=True,terms=2078,windows=2067) and z['bases']==11 and z['rebates']==8
        assert [r['v5'] for r in z['rows'] if r['closed'] and r['v5'] in old]==closed
    return dict(scope=[18,1,0],axis='v5',parent=old,closed=closed,remaining=left)


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--check',action='store_true')
    print(json.dumps(run(a.parse_args().check),sort_keys=True,separators=(',',':')))
