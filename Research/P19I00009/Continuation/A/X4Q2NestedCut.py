"""x4 Q2 exact follow-on cuts in each independently compulsory owner partition."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4Q2PriceCut import run as prior
from X4LowTwoNested import run as nested,W


def run(cold):
    d=Path(__file__).resolve().parent;p=prior(False);assert p==json.loads((d/'X4Q2PriceCutReceipt.json').read_bytes());s=p['scope'];z={}
    for q,h,dom in ((331711,16,[6,10]),(418699,14,[2,8,10,12])):
        a=p['branches'][str(q)];assert a['scope']==s and h in a['remaining'];r=json.loads((d/f'X4LowTwoNested{q}Receipt.json').read_bytes());assert r['scope']==s+[q,h] and r['owner']==W[q] and r['new_original_exclusions']==[] and r['closed'] and r['remaining']==[] and r['live']==dom
        assert [x['height'] for x in r['results']]==dom and all(x['closed'] and x['scope']==s+[q,h,W[q],x['height']] for x in r['results']);assert not cold or nested(q,[])==r
        z[str(q)]=dict(scope=s,owner=q,initial=a['remaining'],cut=[h],remaining=[e for e in a['remaining'] if e!=h])
    return dict(scope=s,sextic_owner=p['sextic_owner'],sextic_remaining=p['sextic_remaining'],branches=z,key=p['key'],budget_exponent=p['budget_exponent'],new_original_exclusions=[],cold=cold)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('X4Q2NestedCutReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
