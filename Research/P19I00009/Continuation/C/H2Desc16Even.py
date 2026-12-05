"""Cold even-child scoped cuts under f18/h2 primary exponent 16."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H2Desc as D,Multi,H18Linear as L
from Scope import T,S


def terminal(k,r,kn,ts,s):
    q=D.Q[16];triple=(T,S,q);four=(*ts,q)
    a=Multi.mixed(2,r,kn,banned=s['absent_bases'],receivers=triple)
    assert a['scope']==k and {'other','exterior_named'}<=set(a['strict_roles'])
    b=L.examine(k,r,kn,four,s);assert b['scope']==k and tuple(b['targets'])==four and b['closed_interior']
    return dict(scope=k,triple=a,linear=b,closed=b['closed_exterior'])


def run(e):
    assert __debug__ and e in (4,6)
    d=D.run(16,heights=(e,),inspect=terminal)
    if e==6:assert d['closed']
    return d


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('e',type=int,choices=(4,6));ap.add_argument('--check',action='store_true');a=ap.parse_args();z=json.loads(json.dumps(run(a.e)))
    if a.check:assert z==json.loads((HERE/f'H2Desc16Even{a.e}Receipt.json').read_bytes())
    print(json.dumps(z,indent=2))
