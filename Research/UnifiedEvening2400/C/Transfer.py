"""Transfer a four-coordinate return cap to the fourth exact root-19 prefix."""
import json,sys
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
import OrderFull as o
# Now X and height cap differ, so change them before generating any root classes.
o.H=(222,18,22,6);o.CAP=(222,17,21,5);o.X=prod(p**h for p,h in zip(o.P,o.H));o.R=o.B//o.X
o.height.cache_clear();o.alternatives.cache_clear()
# Uses fifth-prefix order listing only for the first 3026 lengths. Deal with
# every remaining possible length by actual size: then x^3026 <= B/X,
# so its prime base must be 3 (5^3026 already too large), which supplies 0.
assert o.X*5**3026>o.B
assert all(pow(3,(p-1)//( (p-1)&-(p-1)),p)!=1 for p in o.P)
if __name__=='__main__':
    assert __debug__
    results=o.run(); D=prod((p**(h+1)-1)//(p-1) for p,h in zip(o.P,o.H))
    for p in o.P:
        while D%p==0:D//=p
    E=prod(p**a for p,a in zip(o.P,o.CAP)); lower=(E*o.X*D+2*o.B-1)//(2*o.B)
    assert lower>results['J_upper']
    results['J_required']=lower
    print(json.dumps(results,indent=2))
