"""Strict x30 final h2 V32587 contraction through complete conditional V18 and V22."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X30TwoFive import run as prior
from X30UpperOwner import run as owner,WR


def run(cold):
    d=Path(__file__).resolve().parent;b=prior(False);assert b==json.loads((d/'X30TwoFiveReceipt.json').read_bytes()) and {18,22}<=set(b['remaining'])
    for h,dom in ((18,[2,4,6]),(22,[2,4])):
        s=b['scope']+[b['owner'],h];w=WR[h];z=json.loads((d/f'X30UpperOwner{h}PriceReceipt.json').read_bytes());assert z['scope']==s and z['owner']==w and z['live']==dom and z['new_original_exclusions']==[] and z['remaining']==[] and z['closed']
        assert [r['height'] for r in z['results']]==dom and all(r['closed'] and r['scope']==s+[w,r['height']] for r in z['results']);assert not cold or owner(h,[],False)==z
    m=[h for h in b['remaining'] if h not in (18,22)];assert m==[6,30,36]
    return dict(scope=b['scope'],owner=b['owner'],initial=b['remaining'],cut=[18,22],remaining=m,budget_exponent=b['budget_exponent'],key=b['key'],new_original_exclusions=[],cold=cold)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('X30TwoThreeReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
