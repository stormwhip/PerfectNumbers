"""Authenticate full h72 primary2 secondary10 demand and price its roles."""
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from H72V2Child12 import project

FACTORS=(661,124869779,128414760886234170075456678280194241559474342143077392015461390439284289597443602498211561095679)

if __name__=='__main__':
    z=project(10,FACTORS)
    if '--check' in sys.argv:assert z['closed']
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
