"""Close the x4 Q=25439 height 8 branch; only its Q2/Q4 partition survives."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4LowFourEight import run as prior
from X4LowEightSix import run as six,V
from X4LowOwner import run as owner


def run(cold):
    d=Path(__file__).resolve().parent;p=prior(False);assert p==json.loads((d/'X4LowFourEightReceipt.json').read_bytes())
    a=p['branches']['8'];sc=a['scope'];u=a['owner'];assert p['sextic_remaining']==[2,4,8] and a['remaining']==[6,12]
    z=json.loads((d/'X4LowEightSixReceipt.json').read_bytes());assert z['scope']==sc+[u,6] and z['owner']==V and z['closed'] and z['live']==[1,2,4,5,8,9] and z['remaining']==[] and z['new_original_exclusions']==[] and all(r['closed'] for r in z['results']);assert not cold or six([],False)==z
    z=json.loads((d/'X4LowOwner8H12Receipt.json').read_bytes());assert z['scope']==sc and z['owner']==u and z['live']==a['initial'] and z['new_original_exclusions']==[] and len(z['results'])==1 and z['results'][0]['closed'] and z['results'][0]['scope']==sc+[u,12];assert not cold or owner(8,[12])==z
    return dict(scope=p['scope'],sextic_owner=p['sextic_owner'],sextic_closed=[8],sextic_remaining=[2,4],new_original_exclusions=[],cold=cold,key=p['key'],budget_exponent=p['budget_exponent'])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('X4SexticTwoReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
