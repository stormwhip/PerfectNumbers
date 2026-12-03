"""Complete secondary factorization and exact Euler prices for f18.h28."""
import json
from math import prod
from pathlib import Path
import sys
C=Path(__file__).resolve().parent
sys.path.insert(0,str(C.parent/'D'))
from Linear import price
from Survey import O,R
from BigPrime import PrimeRegistry

F=(5947727,14649603413869266094126574951898671,
   42526362956769321296169587048864899850955315395041848262425539134773976844166497603758733)

def run():
    assert __debug__
    s=R.SECOND[18]; assert prod(F)==R.C.sigma(s,28)
    reg=PrimeRegistry(json.loads((C/'H28Registry.json').read_bytes())); base=O.owner_registry()
    assert all(reg(r) for r in F)
    try:
        O.owner_registry=lambda:lambda r: base(r) or r in reg.subjects
        a,b,h,roles,peaks=price({19:30,R.T:18,s:28},F)
    finally:O.owner_registry=base
    floor=lambda z:len(str(int(z)))-1
    return dict(cell=[18,28],factors=list(map(str,F)),old_floor=floor(a),new_floor=floor(b),
                named_nonlinear_floor=floor(h),role_floors=roles,role_peaks=peaks,closed=b>R.B)

if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    z=run()
    if '--check' in sys.argv:assert z==json.loads((C/'H28PriceReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
