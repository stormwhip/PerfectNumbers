"""Strict x30 final h2 mandatory V32587 reduction through its height 16."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X30TwoEight import run as prior
from X30SixteenOwner import run as owner,W


def run(cold):
    d=Path(__file__).resolve().parent;b=prior(False);assert b==json.loads((d/'X30TwoEightReceipt.json').read_bytes()) and 16 in b['remaining'];s=b['scope']+[b['owner'],16]
    z=json.loads((d/'X30SixteenOwnerPriceReceipt.json').read_bytes());assert z['scope']==s and z['owner']==W and z['new_original_exclusions']==[] and z['remaining']==[] and z['closed']
    assert z['live']==[1,2,4,5,6,8,9,10] and [r['height'] for r in z['results']]==z['live'] and all(r['closed'] and r['scope']==s+[W,r['height']] for r in z['results']);assert not cold or owner([],False)==z
    m=[h for h in b['remaining'] if h!=16];assert m==[6,18,22,24,28,30,36]
    return dict(scope=b['scope'],owner=b['owner'],initial=b['remaining'],cut=[16],remaining=m,budget_exponent=b['budget_exponent'],key=b['key'],new_original_exclusions=[],cold=cold)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('X30TwoSevenReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
