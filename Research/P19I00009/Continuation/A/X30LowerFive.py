"""Bind anchor 2 x30 owner 54251 strict exact refinement from twelve to five live heights."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X30LowerGeometry import run as geometry


def run(cold):
    d=Path(__file__).resolve().parent;p=json.loads((d/'X30SplitReceipt.json').read_bytes());sc=p['scope'];u=p['owner'];live=p['open'];cuts=[16,18,22,26,28,30,36];out=[]
    assert (sc,u,live)==([2,6,2,719850697,30],54251,[2,6,8,10,12,16,18,22,26,28,30,36])
    for h in cuts:
        z=json.loads((d/f'X30LowerGeometry{h}Receipt.json').read_bytes());assert z['closed'] and z['scope']==sc+[u,h] and z['new_original_exclusions']==[]
        assert not cold or geometry(h)==z;out.append(h)
    assert out==cuts
    return dict(scope=sc,owner=u,initial=live,cut=cuts,remaining=sorted(set(live)-set(cuts)),new_original_exclusions=[],cold=cold,key=[19,30],budget_exponent=2400)

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--cold',action='store_true');a.add_argument('--check',action='store_true');p=a.parse_args();z=run(p.cold)
    if p.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('X30LowerFiveReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
