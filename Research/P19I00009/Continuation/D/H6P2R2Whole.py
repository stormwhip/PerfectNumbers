"""Compose P²/R² whole scope only if its final W^4 child checks."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from LowPacket import child
from H6P2R2 import P,R,W


def run():
    assert __debug__
    key=[18,6,P,2,R,2]
    a=child('H6P2R2Partial.py');w=a['initial']
    assert a['key']==[19,30] and a['scope']==key and a['owner']==W
    assert w==[2,4,6,8,10,12] and a['remaining']==[4] and a['strict_naked_tail']==25
    assert a['excluded']==sorted(set(w)-{4}) and not a['whole_second_cells_closed']
    b=child('H6W4Whole.py');assert b['scope']==key+[W,4] and b['closed']
    return dict(scope=key,key=[19,30],owner=W,initial=w,strict_naked_tail=25,excluded=w,remaining=[],closed=True,whole_second_cells_closed=[])

if __name__=='__main__':
    z=run();assert z==json.loads((HERE/'H6P2R2WholeReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
