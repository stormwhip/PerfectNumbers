"""Cold combine only exact R^12/R^14/R^16 siblings, leaving R²/R⁴ explicit."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6P2R2 import P,R
from LowPacket import child


def run():
    assert __debug__;key=[18,6,P,2]
    a=child('H6Nested.py','2','--check-p2');assert a['scope']==key and a['owner']==R
    axis=a['axis'];assert axis==list(range(2,25,2)) and a['tail']==51
    assert a['cuts']==[18,20,22,24]
    b=child('H6RSupport.py','14','--check');assert b['scope']==key and b['owner']==R and b['cuts']==[14]
    c=child('H6RPrice.py','16','12','--check');assert c['scope']==key and c['owner']==R and c['cuts']==[16,12]
    cut=sorted(a['cuts']+b['cuts']+c['cuts']);live=sorted(set(axis)-set(cut))
    assert live==[2,4,6,8,10]
    return dict(key=[19,30],scope=key,owner=R,initial=axis,strict_naked_tail=51,excluded=cut,remaining=live,closed=False,whole_second_cells_closed=[])

if __name__=='__main__':
    z=run()
    assert z==json.loads((HERE/'H6P2NarrowReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
