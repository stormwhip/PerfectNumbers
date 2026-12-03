"""Fixed Euler f18 h9: factor output and pay all resulting ordinary roles."""
from math import prod
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H32Preflight import R,T,S,O
from Survey import state,floor
from ManyTargets import cost

FACTORS={2:1,5:2,11:1,191:1,491:1,3571:1,4241:1,12611:1,13299301:1,3387025885365091:1}

def run():
    assert __debug__
    fixed={19:30,T:18,S:9}; known=tuple(p for p in FACTORS if p!=2)
    reg=O.owner_registry(); assert all(reg(p) for p in (*fixed,*known))
    assert prod(p**e for p,e in FACTORS.items())==R.C.sigma(S,9)
    assert R.C.sigma(19,30)==T and R.C.sigma(T,18)%S==0
    X,output,D=state(fixed)
    assert all(D%p==0 for p in known)
    pay=cost(fixed,(T,S),known)[0]
    return {'scope':[18,9], 'facts':FACTORS,'fixed_ordinary_lower_floor':floor(pay),'closed':pay>R.B}

if __name__=='__main__':
    print(json.dumps(run(),sort_keys=True))
