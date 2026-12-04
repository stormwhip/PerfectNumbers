"""Close the exact R^10 sibling with complete same-key Euler roles."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6P2R2 import P,R
from LowPacket import child


def run():
    assert __debug__;key=[18,6,P,2,R,10]
    x=child('H6RPrice.py','10');assert x['scope']==key[:-2] and x['owner']==R and x['checked']==[10]
    assert len(x['results'])==1
    a=x['results'][0];assert a['scope']==key and a['strict_roles']==['exterior_named','other']
    assert a['counts']['exterior_named']==0 and a['other_floor']==2667
    b=child('H6RLinear.py','10','--alt','--exterior','--check')
    assert b['scope']==key and b['closed_interior'] and b['closed_exterior'] and b['coordinates']==226 and b['work']==631952
    return dict(scope=key,closed=True,roles=dict(other_floor=2667,named_exterior=0,anonymous_interior=True,anonymous_exterior=True),whole_second_cells_closed=[])

if __name__=='__main__':
    z=run();assert z==json.loads((HERE/'H6R10WholeReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
