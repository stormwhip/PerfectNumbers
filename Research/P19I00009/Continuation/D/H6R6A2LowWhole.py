"""Same-key strict linear/nonlinear closure of the Q^6 and Q^8 siblings."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6R6Nested import A,KEY,FACT
from LowPacket import child


def run():
    assert __debug__;Q=FACT[2][-1];key=KEY+[A,2];a=child('H6R6Nested.py','2','6','8')
    assert a['scope']==key and a['owner']==Q and a['excluded']==[8] and len(a['results'])==2
    z,w=a['results'];x=key+[Q,6];assert z['scope']==x and z['other_floor']==2620
    assert z['strict_roles']==['exterior_named','other'] and z['counts']['exterior_named']==0
    assert w['scope']==key+[Q,8] and w['closed'] and w['other_floor']==2740
    assert w['strict_roles']==['exterior_named','exterior_unnamed','interior','other'] and w['counts']==dict(exterior_named=0,exterior_unnamed=0,interior=0)
    b=child('H6R6Linear.py','2','6','--extra');assert b['scope']==x and b['raw_floor']==2801
    assert b['inside']==dict(closed=True,tested=0,remaining=0) and b['exterior']==[[0,0]]*4
    return dict(scope=key,owner=Q,excluded=[6,8],closed=False)

if __name__=='__main__':print(json.dumps(run(),sort_keys=True))
