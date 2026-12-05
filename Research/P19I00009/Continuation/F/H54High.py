"""Cold replay of exactly the h54 height-13 and height-14 exclusions."""
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H54 import E,L,check_low,root

if __name__=='__main__':
    assert __debug__
    rows=root();spec=E.split(rows,L)
    for e in (14,13):
        assert e in spec
        z=check_low(rows,L,e)
        assert z['closed']
        if e==14:assert z['price_coordinates']==z['interior']==z['exterior']==0 and z['nonlin_floor']==3483
        else:assert z['why']=='fixed_euler' and z['floor']==3470
        print(json.dumps(z),flush=True)
