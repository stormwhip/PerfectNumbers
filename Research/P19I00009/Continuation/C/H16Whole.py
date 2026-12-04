"""Cold union of the original exact f18/h16 primary axis and its child refinements."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H16SquareRoles import H,P,R
from H20Whole import check
from Scope import scope


def run(*,receipts_only=False):
    assert __debug__ and H==16
    root=[18,H];p=root+[P,2];r=p+[R,2];q=r+[38011,2];u=q+[1321,2];st=[]
    def stage(name,fn=None):
        n=f'{name}Receipt.json';z=json.loads((HERE/n).read_bytes()) if receipts_only or fn is None else fn()
        st.append(check(n,z));return z
    a=stage('H1416');z=next(t for t in a['fibers'] if t['scope']==root)
    assert z['owner']==str(P) and z['axis']==[1,2,4,5,6,8,9] and z['tail']==20 and z['remaining']==[1,2]
    e=stage('H16Euler');assert e['scope']==root+[P,1] and e['closed']
    # All parent packets below have separate frozen cold entry points.  The
    # current whole-cell entry replays only the last previously open child.
    a=stage('H16PostLowCompose');assert a['scope']==p and a['owner']==R and a['remaining']==[2] and not a['closed']
    b=stage('H16Child2Compose');assert b['scope']==r and b['owner']==38011 and b['remaining']==[2] and not b['closed']
    c=stage('H16DeepCompose');assert c['scope']==q and c['owner']==1321 and c['remaining']==[2] and not c['closed']
    from H16DeepBatches import run as fifth
    d=stage('H16Child2Fifth2HighWhole',lambda:fifth(2))
    assert d['scope']==u and d['closed'] and not d['remaining']
    return dict(scope=root,exact_fixed_rows=list(scope(H).items()),closed_cells=[root],
                primary=dict(owner=str(P),axis=z['axis'],tail=z['tail'],remaining=[]),stages=st,closed=True)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');ap.add_argument('--bind-receipts',action='store_true');a=ap.parse_args()
    assert not (a.check and a.bind_receipts)
    z=json.loads(json.dumps(run(receipts_only=a.bind_receipts)))
    if a.check:assert z==json.loads((HERE/'H16WholeReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
