"""Exact h16 R²/38011² fourth-axis cover; only the deepest 1321² remains."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H16DeepTerminal as D,H16DeepBatches as B
from H16SquareRoles import H,P,R
from H20Whole import check


def run(*,receipts_only=False):
    assert __debug__
    k=[18,H,P,2,R,2,38011,2];st=[]
    def stage(n,fn):
        f=f'{n}Receipt.json';d=json.loads((HERE/f).read_bytes()) if receipts_only else fn();st.append(check(f,d));return d
    a=stage('H16Child2Fourth2High',lambda:D.Q.run(2,high=True));live=set(a['remaining'])
    assert a['scope']==k and a['owner']=='1321' and len(a['axis'])==82 and a['tail']==219
    assert live==D.Q_ES|{2,6,8}
    b=stage('H16Child2Fourth2Terminal',lambda:B.run(0))
    assert b['scope']==k and set(b['exact_heights_excluded'])==D.Q_ES and not b['closed']
    assert all(z['scope']==k+[1321,e] and z['closed'] for z,e in zip(b['cuts'],sorted(D.Q_ES))) and len(b['cuts'])==len(D.Q_ES)
    live-=D.Q_ES
    for e in (6,8):
        z=stage(f'H16Child2Fifth{e}Whole',lambda:D.fifth(e,()))
        assert z['scope']==k+[1321,e] and z['closed'] and not z['remaining'];live.remove(e)
    assert live=={2}
    return dict(scope=k,owner=1321,stages=st,exact_heights_excluded=sorted(set(a['axis'])-live),remaining=[2],closed=False)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');ap.add_argument('--bind-receipts',action='store_true');a=ap.parse_args()
    assert not(a.check and a.bind_receipts)
    z=json.loads(json.dumps(run(receipts_only=a.bind_receipts)))
    if a.check:assert z==json.loads((HERE/'H16DeepComposeReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
