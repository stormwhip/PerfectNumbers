"""H16 primary-square child R4/R6 whole, not the original h16 cell."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H16Children46 as A,H16Children46Upper as U,H16Fourth46Whole as W,H16Post as P
from H20Whole import check


def run(v,*,receipts_only=False):
    assert __debug__ and v in A.Q
    q=A.Q[v];k=[18,P.A.H,P.A.P,2,P.A.R,v];st=[]
    for n,fn,e,whole in ((f'H16Child{v}Upper',U.run,k,False),(f'H16Fourth{v}Whole',W.run,k+[q,2],True)):
        name=f'{n}Receipt.json';z=json.loads((HERE/name).read_bytes()) if receipts_only else fn(v)
        st.append(check(name,z));assert z['scope']==e and z['closed'] is whole
        assert z['remaining']==([] if whole else [2])
        if not whole:
            assert int(z['owner'])==q and z['exact_heights_excluded']==[4,6,8,10,12]
    return dict(scope=k,stages=st,remaining=[],closed=True)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('v',type=int,choices=tuple(A.Q));ap.add_argument('--check',action='store_true');ap.add_argument('--bind-receipts',action='store_true');a=ap.parse_args()
    assert not(a.check and a.bind_receipts)
    z=json.loads(json.dumps(run(a.v,receipts_only=a.bind_receipts)))
    if a.check:assert z==json.loads((HERE/f'H16Child{a.v}WholeReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
