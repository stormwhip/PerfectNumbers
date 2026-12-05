"""Bind exact middle-height cuts for the two independently compulsory x4/Q2 owners."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4Q2GeometryCut import run as geom
from X4Q2NestedCut import run as prior
from X4Q2MiddleOwner import run as owner,BASE


def run(cold):
    d=Path(__file__).resolve().parent;a=prior(False);g=geom(False);assert g==json.loads((d/'X4Q2GeometryCutReceipt.json').read_bytes()) and a==json.loads((d/'X4Q2NestedCutReceipt.json').read_bytes());s=a['scope'];assert s==g['scope'];o={}
    for q,cuts in ((331711,{18:[2,4],22:[2,4]}),(418699,{18:[2,4,6,8,10]})):
        live=g['remaining'] if q==331711 else a['branches'][str(q)]['remaining'];assert set(cuts)<=set(live)
        for h,H in cuts.items():
            z=json.loads((d/f'X4Q2MiddleOwner{q}H{h}Receipt.json').read_bytes());w=max(BASE[q,h]);assert z['owner']==w and z['scope']==s+[q,h] and z['new_original_exclusions']==[] and z['closed'] and z['live']==H and z['remaining']==[]
            assert [r['height'] for r in z['results']]==H and all(r['closed'] and r['scope']==s+[q,h,w,r['height']] for r in z['results']);assert not cold or owner(q,h)==z
        o[str(q)]=dict(scope=s,owner=q,initial=live,cut=list(cuts),remaining=[h for h in live if h not in cuts])
    return dict(scope=s,branches=o,key=a['key'],budget_exponent=a['budget_exponent'],new_original_exclusions=[],cold=cold)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('X4Q2MiddleCutReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
