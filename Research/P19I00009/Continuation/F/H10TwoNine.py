"""Cold exact h10 P2/Q9 fixed Euler exclusion."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H10TwoSmall import check,P,Q


def verify():
    assert __debug__;z=check(9,'first');assert z['closed'] and z['why']=='fixed_euler' and z['floor']==3298 and z['bans']==(5,7)
    return dict(scope=[12,10,P,2,Q,9],**z)

if __name__=='__main__':
    assert sys.argv[1:]==['--check'];print(json.dumps(verify()),flush=True)
