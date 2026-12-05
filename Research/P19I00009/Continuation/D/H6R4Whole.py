"""Bind same-scope Q² roles and exhausted Q axis, closing P²/R^4 only."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6R4Axis import Q,KEY
from LowPacket import child


def run():
    assert __debug__;key=KEY+[Q,2]
    a=child('H6R4Axis.py','--check-high');assert a['scope']==KEY and a['owner']==Q and a['tail']==16
    assert a['initial']==[2,4,6] and a['cut']==[4,6] and a['remaining']==[2]
    b=child('H6R4Axis.py','2','--price');assert b['scope']==KEY and b['owner']==Q and b['initial']==a['initial']
    assert len(b['results'])==1 and b['results'][0]['scope']==key
    p=b['results'][0]['price'];assert p['scope']==key and p['strict_roles']==['exterior_named','other'] and p['other_floor']==2543 and p['counts']['exterior_named']==0
    c=child('H6R4Q2Linear.py','exterior');assert c['scope']==key and c['closed_interior'] and c['closed_exterior']
    assert c['raw_floor']==2733 and c['exterior_coordinates']==72 and c['exterior_work']==52324
    return dict(key=[19,30],scope=KEY,owner=Q,initial=a['initial'],strict_naked_tail=16,excluded=[2,4,6],remaining=[],closed=True,whole_second_cells_closed=[])

if __name__=='__main__':
    z=run();assert z==json.loads((HERE/'H6R4WholeReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
