"""Link arbitrary-subset DFS satellite pricing with the two older, reserved rebates."""
from pathlib import Path
from math import gcd
import sys
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];sys.path.insert(0,str(HERE))
from NetBudget import RESEARCH,Z,P,S,D
FAMILY=frozenset((138902479,104638903,14716545665249,325315045204823183))

def proof():
    sys.path.insert(0,str(ROOT/'DualKeyBreakthrough2400'/'Theory'))
    from ReserveGrid import improved,getk
    from Summary import banks
    assert __debug__ and all(t>Z.T and gcd(t,P*S*D)==1 and (t%4!=1 or gcd((t+1)//2,7*11*19)>1) for t in FAMILY)
    raw=banks(39,20);better=improved()
    assert ((getk(raw,268,101)+15)//16,(getk(better,268,101)+15)//16)==(297,237)
    return True
if __name__=='__main__':assert proof(); print('PASS reserved rebate-owner bound 237')
