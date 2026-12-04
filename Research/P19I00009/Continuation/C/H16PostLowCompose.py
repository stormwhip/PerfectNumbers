"""Cold h16 child-axis refinement from post-r16 remaining 2/4/6 to 2."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H16Children46Whole as W
from H16SquareRoles import H,P,R
from H20Whole import check


def run(*,receipts_only=False):
    assert __debug__
    k=[18,H,P,2];parent='H16PostComposeReceipt.json';a=json.loads((HERE/parent).read_bytes());hist=check(parent,a)
    assert a['scope']==k and a['owner']==R and a['remaining']==[2,4,6] and not a['closed']
    stages=[];live=set(a['remaining'])
    for e in (4,6):
        path=f'H16Child{e}WholeReceipt.json';z=json.loads((HERE/path).read_bytes()) if receipts_only else W.run(e)
        stages.append(check(path,z));assert z['scope']==k+[R,e] and z['closed'] and not z['remaining'];live.remove(e)
    assert live=={2}
    return dict(scope=k,owner=R,post_r16=hist,parent_remaining=a['remaining'],cold_stages=stages,
                new_exact_heights_excluded=[4,6],remaining=[2],closed=False)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');ap.add_argument('--bind-receipts',action='store_true');a=ap.parse_args()
    assert not (a.check and a.bind_receipts)
    z=json.loads(json.dumps(run(receipts_only=a.bind_receipts)))
    if a.check:assert z==json.loads((HERE/'H16PostLowComposeReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
