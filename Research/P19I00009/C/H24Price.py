"""Exact emitter-specific Euler pricing using the fully factored h24 secondary output."""
from pathlib import Path
import json
import sys
C=Path(__file__).resolve().parent
sys.path.insert(0,str(C))
from H24Factors import authenticate,S,T,R,O
from Linear import price


def run():
    factors,reg=authenticate(); inherited=O.owner_registry()
    try:
        O.owner_registry=lambda: lambda p: inherited(p) or reg(p)
        old,new,high,branch,peak=price({19:30,T:18,S:24},factors)
    finally:O.owner_registry=inherited
    floor=lambda z:len(str(int(z)))-1
    return dict(cell=[18,24],old_floor=floor(old),new_floor=floor(new),named_nonlinear_floor=floor(high),
                interior_anonymous_floor=branch[0], exterior_anonymous_floor=branch[1],
                exterior_named_floor=branch[2], peak=peak,closed=new>R.B)

if __name__=='__main__':
    z=run()
    if '--check' in sys.argv:
        assert z==json.loads((C/'H24PriceReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
