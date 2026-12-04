"""Strict x4 Q4 reduction: only U2 remains after complete nested U6 cuts."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4LowFourEight import run as initial
from X4LowFourSquare import run as middle,V
from X4LowFourSixLast import run as deeper,W
from X4LowFourSixEnd import run as end,K

def run(cold):
    d=Path(__file__).resolve().parent;a=initial(False);assert a==json.loads((d/'X4LowFourEightReceipt.json').read_bytes());x=a['branches']['4'];assert x['remaining']==[2,6];s=x['scope']+[x['owner'],6]
    for fn,fn_run,sc,prime,rem in (('X4LowFourSquare6EnhancedReceipt.json',lambda:middle(6,[],False),s,V[6],[2]),('X4LowFourSixLastReceipt.json',lambda:deeper([]),s+[V[6],2],W,[2]),('X4LowFourSixEndReceipt.json',lambda:end(True),s+[V[6],2,W,2],K,[])):
        z=json.loads((d/fn).read_bytes());assert z['scope']==sc and z['owner']==prime and z['remaining']==rem and z['new_original_exclusions']==[]
        assert [r['height'] for r in z['results']]==z['live'] and [r['height'] for r in z['results'] if not r['closed']]==rem
        assert all(r['scope']==sc+[prime,r['height']] for r in z['results']);assert not cold or fn_run()==z
    return dict(scope=x['scope'],owner=x['owner'],initial=x['remaining'],cut=[6],remaining=[2],sextic_owner=a['sextic_owner'],sextic_remaining=a['sextic_remaining'],key=a['key'],budget_exponent=a['budget_exponent'],new_original_exclusions=[],cold=cold)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('X4LowFourOnlyReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
