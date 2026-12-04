"""Cold bind exact W²/W⁶ and high W cuts; W⁴ remains explicitly open."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from LowPacket import child
from H6P2R2 import P,R,W


def run():
    # This deliberately does not import W4 discovery or a later W4 proof.
    assert __debug__
    key=[18,6,P,2,R,2]
    a=child('H6P2R2.py','--check-high')
    assert a['scope']==key and a['owner']==W and a['axis']==[2,4,6,8,10,12] and a['tail']==25
    assert a['cuts']==[8,10,12] and a['remaining']==[2,4,6]
    b=child('H6Fourth.py','--check');assert b['scope']==key+[W,2] and b['closed'] and not b['remaining']
    c=child('H6WRemaining.py','6','--check');assert c['scope']==key+[W,6] and c['closed']
    return dict(key=[19,30],kind='forced_owner_exact_exponents',scope=key,owner=W,
                initial=a['axis'],strict_naked_tail=a['tail'],excluded=[2,6,8,10,12],remaining=[4],
                whole_second_cells_closed=[])

if __name__=='__main__':print(json.dumps(run(),sort_keys=True))
