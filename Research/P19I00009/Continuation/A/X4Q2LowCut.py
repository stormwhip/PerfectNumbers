"""One exact lower 418699-axis cut, retained separately from the 331711 projection."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4Q2MiddleCut import run as prior
from X4Q2LowOwner import run as replay,BASE,W0,J0


def run(cold):
    d=Path(__file__).resolve().parent;b=prior(False);assert b==json.loads((d/'X4Q2MiddleCutReceipt.json').read_bytes());s=b['scope'];q,h=418699,10;w=max(BASE[q,h]);a=b['branches'][str(q)];assert h in a['remaining']
    z=json.loads((d/'X4Q2LowOwner418699H10Receipt.json').read_bytes());assert z['scope']==s+[q,h] and z['owner']==w and z['new_original_exclusions']==[] and z['closed'] and z['live']==list(W0) and z['remaining']==[]
    assert [r['height'] for r in z['results']]==z['live'] and all(r['closed'] and r['scope']==s+[q,h,w,r['height']] for r in z['results']);r=next(r for r in z['results'] if r['height']==2);j=max(W0[2]);assert r['nested_owner']==j and r['nested_live']==list(J0) and [x['height'] for x in r['nested']]==list(J0) and all(x['closed'] and x['scope']==r['scope']+[j,x['height']] for x in r['nested'])
    assert not cold or replay()==z
    return dict(scope=s,owner=q,initial=a['remaining'],cut=[h],remaining=[k for k in a['remaining'] if k!=h],key=b['key'],budget_exponent=b['budget_exponent'],new_original_exclusions=[],cold=cold)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('X4Q2LowCutReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
