"""Strict x30 final h2 V32587 contraction through exact geometry at 30 and 36."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X30TwoThree import run as prior
from X30CommonFactor import run as axis


def run(cold):
    d=Path(__file__).resolve().parent;b=prior(False);assert b==json.loads((d/'X30TwoThreeReceipt.json').read_bytes()) and b['remaining']==[6,30,36]
    live=list(range(2,89,2));s=b['scope'];w=b['owner']
    for h in (30,36):
        z=json.loads((d/f'X30CommonFactor0V{h}CrtReceipt.json').read_bytes());assert z['scope']==s and z['owner']==w and z['live']==live and z['new_original_exclusions']==[] and z['remaining']==[k for k in live if k!=h]
        r,=z['results'];assert r['height']==h and r['closed'] and r['scope']==s+[w,h] and r['carrier']==[] and r['geometry']['coordinates']=={30:28848,36:28579}[h] and not (any(r['geometry']['interior_block']) or any(r['geometry']['ordinary_placement']) or r['geometry']['named_placement']);assert not cold or axis(0,[h],True,True)==z
    return dict(scope=s,owner=w,initial=b['remaining'],cut=[30,36],remaining=[6],budget_exponent=b['budget_exponent'],key=b['key'],new_original_exclusions=[],cold=cold)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('X30TwoOneReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
