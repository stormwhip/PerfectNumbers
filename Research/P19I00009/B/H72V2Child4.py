"""Authenticate full h72 primary2 secondary4 demand and price its roles."""
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from H72V2Child12 import project

FACTORS=(31,41,32251,954221,33306941,1973499616798736848621)

if __name__=='__main__':
    r='--roles' in sys.argv or '--carrier' in sys.argv
    z=project(4,FACTORS,roles=r,carrier_role='--carrier' in sys.argv)
    if '--check' in sys.argv:
        assert z['floors']==[2651,2253]
        if r:assert not (z['named_exterior'] or z['free_count'] or z['interior_count'])
        if '--carrier' in sys.argv:assert z['carrier']==[(13,19275,227),(73,4921,103)] and not z['closed']
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
