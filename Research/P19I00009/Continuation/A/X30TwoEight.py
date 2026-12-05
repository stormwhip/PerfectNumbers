"""Strict x30 root h2 mandatory V32587 refinement, remaining eight heights."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X30TwoNine import run as prior
from X30TwoOwners import run as nested,WR
from X30CommonFactor import run as gain


def run(cold):
    d=Path(__file__).resolve().parent;b=prior(False);assert b==json.loads((d/'X30TwoNineReceipt.json').read_bytes()) and 12 in b['remaining'];s=b['scope']+[b['owner'],12];w=WR[12];live=[2,4,6,8,10,12,14];good=set()
    tests=(('X30TwoOwners12Receipt.json',None,[8,10,12,14]),('X30TwoOwners12H2Receipt.json',lambda:nested(12,[2],True),[2]),('X30TwoOwners12H4Receipt.json',lambda:nested(12,[4],False),[4]),('X30CommonFactor12H6Receipt.json',lambda:gain(12,[6],False),[6]))
    for name,ev,cut in tests:
        z=json.loads((d/name).read_bytes());assert z['scope']==s and z['owner']==w and z['live']==live and z['new_original_exclusions']==[];assert [r['height'] for r in z['results'] if r['closed']]==cut and all(r['scope']==s+[w,r['height']] for r in z['results'])
        assert z['remaining']==[h for h in live if h not in cut] and not good.intersection(cut);good.update(cut)
        if cold:
            if ev is not None:assert ev()==z
            else:
                a=nested(12,cut,False);assert a['scope']==s and a['owner']==w and a['live']==live and a['remaining']==z['remaining'] and a['results']==[r for r in z['results'] if r['closed']]
    assert good==set(live);m=[h for h in b['remaining'] if h!=12];assert m==[6,16,18,22,24,28,30,36]
    return dict(scope=b['scope'],owner=b['owner'],initial=b['remaining'],cut=[12],remaining=m,budget_exponent=b['budget_exponent'],key=b['key'],new_original_exclusions=[],cold=cold)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('X30TwoEightReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
