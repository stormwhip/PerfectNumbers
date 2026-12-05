"""Cold forced Euler cut under f18/h2 primary exponent 16, child exponent 1."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H2Desc as D,H18Linear as L
from Scope import B


def cut(k,r,kn,ts,s):
    assert k==[18,2,206803,16,D.Q[16],1] and sum(e%2 for e in r.values())==1
    a=L.V.cost(r,ts,kn,details=True);assert a is not None
    raw,discount,_,_,g=a;assert discount==1 and raw>B
    return dict(scope=k,targets=ts,gaps=g,raw_floor=len(str(int(raw)))-1,closed=True)


def run():
    assert __debug__
    return D.run(16,heights=(1,),inspect=cut)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args();z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H2Desc16OddReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
