"""Complete short Euler multiplier windows in nested exponent two."""
from itertools import product
from math import prod
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Domain import R
from H72V2Child2 import authenticated_state
from H72V4Free import compute as base
from H72V4Carrier import compute as carrier


def run():
    assert __debug__
    state=authenticated_state(); ts,g,raw,F,_=base(carrier=True,state=state)
    parent=carrier(state=state); assert [b['coords'] for b in parent['carrier']]==[631,496]
    whole=set(tuple(a) for b in parent['carrier'] for a in b['remaining_coords']); cuts=[]; trials=0; short=0; max_width=10000
    for c in sorted(whole):
        M=prod(p**e for p,e in zip(ts,c)); z=R.B*M*M/raw; cap=min(R.B//F,z.numerator//z.denominator)
        low=3 if M==1 else 1; high=(cap+1)//(2*M)
        size=max(0,(high-low)//2+1)
        if size>max_width:continue
        short+=1; keep=False
        for m in range(low,high+1,2):
            q=2*M*m-1;trials+=1
            if any((q+1)%(p**(e+1))==0 for p,e in zip(ts,c)):continue
            if pow(2,q-1,q)==1:keep=True;break
        if not keep:cuts.append(c)
    remaining=[len(set(map(tuple,b['remaining_coords']))-set(cuts)) for b in parent['carrier']]
    assert (len(whole),short,trials,remaining)==(631,9,1708,[627,492])
    assert cuts==[(0,41,0),(2,26,0),(3,16,1),(5,1,1)]
    return dict(scope=[12,72,2,40043070799,2],coordinate_union=len(whole),short=short,trials=trials,
                excluded=cuts,carrier_remaining=remaining)


if __name__=='__main__':print(json.dumps(run(),sort_keys=True,separators=(',',':')))
