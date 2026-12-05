"""Exhaust H={1,2,4,5} and close exact P²/R^6/A²/Q^4 only."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6R6Deep import Q,A,KEY,PART
from LowPacket import child


def run():
    assert __debug__;key=KEY+[A,2,Q,4];H=PART[2,4][-1]
    a=child('H6R6Deep.py','4','5','4','2','1');assert a['scope']==key and a['owner']==H and a['initial']==[1,2,4,5]
    assert a['strict_naked_tail']==11 and a['excluded']==[1,4,5] and a['remaining']==[2]
    z=[u for u in a['results'] if u['scope']==key+[H,2]];assert len(z)==1
    assert z[0]['other_floor']==2670 and z[0]['strict_roles']==['exterior_named','exterior_unnamed','other']
    assert z[0]['counts']['exterior_named']==z[0]['counts']['exterior_unnamed']==0
    b=child('H6R6Deep.py','4','--interior');assert b['scope']==key+[H,2] and b['closed_interior'] and b['remaining']==0 and b['raw_floor']==2874
    return dict(scope=key,owner=H,strict_naked_tail=11,initial=[1,2,4,5],excluded=[1,2,4,5],remaining=[],closed=True)

if __name__=='__main__':
    z=run();assert z==json.loads((HERE/'H6R6A2Q4Receipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
