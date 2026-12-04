"""Strict x30 final h2 V32587 contraction at heights 24 and 28."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X30TwoSeven import run as prior
from X30UpperOwner import run as owner,WR


def run(cold):
    d=Path(__file__).resolve().parent;b=prior(False);assert b==json.loads((d/'X30TwoSevenReceipt.json').read_bytes()) and {24,28}<=set(b['remaining'])
    for h,dom in ((24,[1]),(28,[6])):
        s=b['scope']+[b['owner'],h];w=WR[h];z=json.loads((d/f'X30UpperOwner{h}FullReceipt.json').read_bytes());assert z['scope']==s and z['owner']==w and z['live']==dom and z['new_original_exclusions']==[] and z['remaining']==[] and z['closed']
        assert [r['height'] for r in z['results']]==dom and all(r['closed'] and r['scope']==s+[w,r['height']] for r in z['results']);assert not cold or owner(h,[],False)==z
    m=[h for h in b['remaining'] if h not in (24,28)];assert m==[6,18,22,30,36]
    return dict(scope=b['scope'],owner=b['owner'],initial=b['remaining'],cut=[24,28],remaining=m,budget_exponent=b['budget_exponent'],key=b['key'],new_original_exclusions=[],cold=cold)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('X30TwoFiveReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
