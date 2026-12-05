"""Compose exact R-axis updates; leaf binders prove each scope independently."""
import argparse,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from LowPacket import child
from H6P2R2 import P,R


def run(children):
    assert __debug__;key=[18,6,P,2]
    a=child('H6P2Narrow.py');assert a['scope']==key and a['owner']==R and a['remaining']==[2,4,6,8,10]
    x=a['initial'];assert x==list(range(2,25,2)) and a['strict_naked_tail']==51
    assert children==sorted(set(children)) and set(children)<={2,4,8,10}
    cut=set(a['excluded']);assert cut=={12,14,16,18,20,22,24}
    for e in children:
        o=child({2:'H6P2R2Whole.py',4:'H6R4Whole.py',8:'H6R8Axis.py',10:'H6R10Whole.py'}[e])
        assert o['scope']==key+[R,e] and o['closed'] and not o.get('remaining') and not o['whole_second_cells_closed']
        cut.add(e)
    return dict(key=[19,30],scope=key,owner=R,initial=x,strict_naked_tail=51,excluded=sorted(cut),remaining=sorted(set(x)-cut),closed=False,whole_second_cells_closed=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('e',nargs='*',type=int);a=p.parse_args()
    z=run(a.e)
    if a.e==[4,8,10]:assert z==json.loads((HERE/'H6P2NextReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
