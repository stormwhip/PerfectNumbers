"""Cold factor authentication and ordinary owner height costs for f18.h13."""
from fractions import Fraction
from math import prod
from pathlib import Path
import json
import sys
C=Path(__file__).resolve().parent
sys.path[:0]=[str(C),str(C.parent.parent/'Dec04Frontier2400'/'Root1930'/'LeadCells')]
from FixedEuler import calc
from ExactState import O,R,state
from PairedPrice import losses

FACTORS=(5,43,4241,2890091,34695907,53387120459,1349274194381,108968620845142283)
T=R.T; S=R.SECOND[18]; FIX={19:30,T:18,S:13}


def run():
    assert __debug__ and 3 in calc(13)['absent_bases']
    reg=O.owner_registry()
    assert all(reg(r) for r in FACTORS) and 2*prod(FACTORS)==R.C.sigma(S,13)
    X,out,D=state(FIX)
    g=18-R.C.valuation(out,T); k=13-R.C.valuation(out,S)
    ex=tuple(sorted(set(FIX)|set(FACTORS)|{3}))
    ordinary=losses(T,S,g,k,R.B//X,ex,True)[0]
    cols={}
    for r in FACTORS:
        c=R.C.valuation(D,r);assert c>0
        cols[r]=[]
        for e in range(c+c%2,c+(R.B//(X*D)).bit_length()+1,2):
            W=r**e
            if X*(D//r**c)*W>R.B:break
            z=R.C.sigma(r,e)
            if z%3==0:continue
            if any(R.C.valuation(z,p)+R.C.valuation(out,p)>f for p,f in FIX.items()):continue
            M=T**R.C.valuation(z,T)*S**R.C.valuation(z,S)
            cols[r].append((e,Fraction(W,M*M)))
        assert cols[r]
    raw=Fraction(X*T**(2*g)*S**(2*k),ordinary)*prod(min(x[1] for x in v) for v in cols.values())
    heights={str(r):[e for e,z in opts if raw*z<=R.B*min(x[1] for x in opts)] for r,opts in cols.items()}
    return {'cell':[18,13], 'ordinary_floor':len(str(int(raw)))-1, 'closed':raw>R.B,
            'owners':{str(r):len(ls) for r,ls in cols.items()},'heights':heights}

if __name__=='__main__':
    z=run()
    if '--check' in sys.argv:assert z==json.loads((C/'H13OwnersReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
