"""Frozen million-scale named market: one exact cut, v5=30."""
from pathlib import Path
import argparse
import json
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1Zero15 import run as parent
from H1ZeroScaledPrice import evaluate


def run(check=False):
    assert __debug__
    old=parent()['remaining']; assert old==list(range(2,32,2))
    left=list(range(2,30,2)); closed=[30]
    if check:
        z=evaluate(1_048_576,(30,28,26),True)
        assert z['scope']==[18,1,0] and z['complete'] and set(old)<=set(z['parent'])
        assert z['diagnostic']==dict(complete=True,terms=2272,windows=2069)
        assert z['bases']==48 and z['rebates']==45
        assert [(r['v5'],r['floor'],r['closed']) for r in z['rows']]==[(30,2408,True),(28,2393,False),(26,2398,False)]
    return dict(scope=[18,1,0],axis='v5',parent=old,closed=closed,remaining=left)


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--check',action='store_true')
    print(json.dumps(run(a.parse_args().check),sort_keys=True,separators=(',',':')))
