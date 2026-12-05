"""h16 R² exact 38011 axis, all but its square; not an original cell."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H16Child2 as A,H16Child2Upper as U,H16Child2FourthWhole as W,H16Child2Eight as E
from H16SquareRoles import H,P,R
from H20Whole import check


def run(*,receipts_only=False):
    assert __debug__
    k=[18,H,P,2,R,2];st=[]
    def stage(n,fn):
        f=f'{n}Receipt.json';d=json.loads((HERE/f).read_bytes()) if receipts_only else fn()
        st.append(check(f,d));return d
    z=stage('H16Child2Upper',U.run);live=set(z['remaining'])
    assert z['scope']==k and int(z['owner'])==A.Q and live=={2,4,6,8} and not z['closed']
    assert set(z['exact_heights_excluded'])==set(range(2,75,2))-live
    for e in (4,6,8):
        z=stage(f'H16Child2Fourth{e}Whole' if e in (4,6) else 'H16Child2Eight',lambda:W.run(e) if e in (4,6) else E.run())
        assert z['scope']==k+[A.Q,e] and z['closed'] and not z.get('remaining');live.remove(e)
    assert live=={2}
    return dict(scope=k,owner=A.Q,cold_stages=st,exact_heights_excluded=list(range(4,75,2)),remaining=[2],closed=False)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');ap.add_argument('--bind-receipts',action='store_true');a=ap.parse_args()
    assert not(a.check and a.bind_receipts)
    z=json.loads(json.dumps(run(receipts_only=a.bind_receipts)))
    if a.check:assert z==json.loads((HERE/'H16Child2ComposeReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
