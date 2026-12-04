"""Bind cold x4 h30/h38 strict descendants; no whole original credit."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4SexticTen import run as parent
from X4SquarePacket import read


def run(cold):
    p=parent(False);sc=p['scope'];Q=p['sextic_owner'];live=p['sextic_remaining']
    a=read('X4SexticThirtyReceipt.json','X4SexticThirty.py',[],cold)
    assert a['scope']==sc+[Q,30] and a['closed'] and a['live']==a['active']==[1,2] and a['new_original_exclusions']==[]
    assert [r['height'] for r in a['results']]==a['live'] and all(r['closed'] and r['scope']==a['scope']+[a['owner'],r['height']] for r in a['results'])
    b=read('X4SexticUpperNew38Receipt.json','X4SexticUpperNew.py',['38'],cold)
    assert b['scope']==sc+[Q,38] and b['closed'] and not b['carrier'] and b['new_original_exclusions']==[]
    h=b['geometry'];assert not any(h['interior_block']) and not any(h['ordinary_placement']) and h['named_placement']==0
    assert live[-2:]==[30,38] and live[:-2]==[2,4,8,10,12,14,16,18]
    return dict(key=p['key'],budget_exponent=p['budget_exponent'],cold=cold,scope=sc,sextic_owner=Q,sextic_remaining=live[:-2],closed_heights=live[-2:],new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('X4SexticEightReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
