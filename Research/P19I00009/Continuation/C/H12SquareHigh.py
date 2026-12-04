"""Cold exact four-role cuts for h12 P^2 daughter heights 8,10,12."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H12Square as A
from H20Whole import check


def run():
    assert __debug__
    a=A.run(); s=check('H12SquareReceipt.json',a)
    ds=[]
    for e in (8,10,12):
        key=[18,A.H,A.P,2,A.Q,e]
        t=next(w for w in a['cuts'] if w['scope']==key)
        assert {'other','exterior_named','exterior_unnamed'}<=set(t['cut']['strict_roles'])
        z=A.linear(e); p=check('H12SquareLinearReceipt.json',z,lambda r:next(b for b in r['fibers'] if b['scope']==key))
        assert z['scope']==key and z['closed_interior'] and z['closed_exterior']
        ds.append(dict(scope=key,cold_stage=p,closed_roles=['other','exterior_named','interior','exterior_unnamed']))
    done=[e for e in a['axis'] if e in a['exact_heights_excluded'] or e in (8,10,12)]
    return dict(scope=a['scope'],owner=a['owner'],axis_stage=s,exact_heights_excluded=done,
                remaining=[e for e in a['axis'] if e not in done],fibers=ds)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H12SquareHighReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
