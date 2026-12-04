"""Bind complete low Q12/Q14 x4 descendants, leave [2,4,8]."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4SexticFive import run as parent
from X4SquarePacket import read


def run(cold):
    p=parent(False);s=p['scope'];Q=p['sextic_owner'];a=read('X4LowOwner12UpperReceipt.json','X4LowOwner.py',['12','4','6','8','10'],cold)
    assert a['scope']==s+[Q,12] and a['remaining']==[2] and a['live']==[2,4,6,8,10]
    assert [r['height'] for r in a['results']]==a['live'][1:] and all(r['closed'] and r['scope']==a['scope']+[a['owner'],r['height']] for r in a['results'])
    z=read('X4LowTwelveSquareReceipt.json','X4LowTwelveSquare.py',[],cold);assert z['scope']==a['scope']+[a['owner'],2] and z['live']==[2,6] and z['closed']
    assert [r['height'] for r in z['results']]==z['live'] and all(r['closed'] and r['scope']==z['scope']+[z['owner'],r['height']] for r in z['results'])
    h=read('X4LowOwner14Receipt.json','X4LowOwner.py',['14'],cold);assert h['scope']==s+[Q,14] and h['live']==[1,6,10,12,13,18] and h['closed'] and not h['remaining']
    assert [r['height'] for r in h['results']]==h['live'] and all(r['closed'] and r['scope']==h['scope']+[h['owner'],r['height']] for r in h['results'])
    assert p['sextic_remaining']==[2,4,8,12,14]
    return dict(key=p['key'],budget_exponent=p['budget_exponent'],cold=cold,scope=s,sextic_owner=Q,sextic_remaining=[2,4,8],closed_heights=[12,14],new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('X4SexticThreeReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
