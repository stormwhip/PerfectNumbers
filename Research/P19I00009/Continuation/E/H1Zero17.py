"""Frozen L16384 scaled-five envelope excludes exactly v5=36,38 here."""
from pathlib import Path
import argparse
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1Zero19 import run as parent
from H1ZeroScaledPrice import evaluate


def run(check=False):
    assert __debug__
    old=parent()['remaining']; assert old==list(range(2,40,2))
    left=list(range(2,36,2)); closed=[36,38]
    if check:
        z=evaluate(16384,old)
        assert z['scope']==[18,1,0] and z['complete'] and set(old)<=set(z['parent'])
        assert z['diagnostic']==dict(complete=True,terms=2091,windows=2067)
        assert z['bases']==13 and z['rebates']==10
        assert [r['v5'] for r in z['rows'] if r['closed']]==closed
        assert [r['floor'] for r in z['rows'] if r['v5'] in (34,36,38)]==[2399,2417,2435]
    return dict(scope=[18,1,0],axis='v5',parent=old,closed=closed,remaining=left)


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--check',action='store_true')
    print(json.dumps(run(a.parse_args().check),sort_keys=True,separators=(',',':')))
