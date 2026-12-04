"""Bind all four distinct Euler roles at h6 P²/R²/W^4."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from LowPacket import child
from H6W4Linear import KEY


def run():
    assert __debug__
    a=child('H6WRemaining.py','4','--price');assert a['scope']==KEY and a['support']['bans']==[5]
    assert a==json.loads((HERE/'H6W4OtherReceipt.json').read_bytes())
    q=a['price'];assert q['scope']==KEY and q['strict_roles']==['exterior_named','other'] and q['other_floor']==2566
    assert q['counts']['exterior_named']==0
    b=child('H6W4Bands.py','interior','check');assert b['scope']==KEY and b['role']=='interior' and b['closed_role']
    assert b['boxes']==34 and b['verified']==216 and not b['pending']
    c=child('H6W4Bands.py','exterior','check');assert c['scope']==KEY and c['role']=='exterior' and c['closed_role'] and not c['pending']
    assert c['boxes']==683 and c['verified']==2264 and not c['roots']
    return dict(scope=KEY,closed=True,roles=dict(other_floor=q['other_floor'],named_exterior=0,anonymous_interior=b,anonymous_exterior=c))

if __name__=='__main__':
    z=run();assert z==json.loads((HERE/'H6W4WholeReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
