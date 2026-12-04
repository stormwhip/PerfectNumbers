"""Exact x30 54251 strict refinement: only heights 2 and 8 remain."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X30LowerFive import run as parent
from X30LastAxis import run as axis,V


def run(cold):
    p=Path(__file__).resolve().parent;b=parent(False);assert dict(b,cold=False)==json.loads((p/'X30LowerFiveReceipt.json').read_bytes()) and b['remaining']==[2,6,8,10,12]
    cuts=[6,10,12]
    for h in cuts:
        z=json.loads((p/f'X30LastAxis{h}Receipt.json').read_bytes());assert (z['scope'],z['owner'],z['remaining'],z['new_original_exclusions'])==(b['scope']+[b['owner'],h],V[h],[],[]) and z['closed'] and all(r['closed'] for r in z['results']) and [r['height'] for r in z['results']]==z['live']
        assert not cold or axis(h,[])==z
    return dict(scope=b['scope'],owner=b['owner'],initial=b['remaining'],cut=cuts,remaining=[2,8],new_original_exclusions=[],budget_exponent=2400,key=[19,30],cold=cold)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('X30LowerTwoReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
