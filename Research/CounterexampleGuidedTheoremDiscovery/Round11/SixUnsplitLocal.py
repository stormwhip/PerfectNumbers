"""Cold local arithmetic for one exact fourth split per unsplit f18:g6 height."""
import json
from pathlib import Path
from math import prod
import sys
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'Round10'),str(HERE.parent/'Round7')]
from EighteenSixReturn import P,Q,Z,C,child_domain
from AutoAbsence import PrimeRegistry,require,domain,sigma

PIVOTS={2:84456877,46:1223,60:1379089,72:2551}


def replay():
    require(__debug__,'do not use -O')
    fixture=json.loads((HERE.parent/'Round4/CompulsoryF18.json').read_bytes())
    require(fixture['first']==18 and fixture['proof']['pivot']==P and 18 in domain()[0],'bad anchor')
    require(PrimeRegistry({str(P):fixture['ecpp'][str(P)]})(P) and sigma(Q,18)%P==0,'unforced second pivot')
    rr=child_domain([(7,24),(Q,18)],(19,),P)[0]['6']
    require(C.pc.prime64(Z) and sigma(P,6)%Z==0,'unforced third pivot')
    heights,tail=child_domain(rr,(19,),Z); out={}
    small=[p for p in range(3,1000,2) if C.pc.prime64(p)]
    for h,p in PIVOTS.items():
        row=heights[str(h)];state=C.State(row)
        require(C.pc.prime64(p) and state.D%p==0,'unforced fourth pivot')
        children,end=child_domain(row,(19,),p); closed={}
        for k,child in children.items():
            s=prod(sigma(q,h) for q,h in child); fixed=dict(child)
            lower={q:min(h,24) for q,h in child}; slot=any(h%2 for h in fixed.values())
            for q in small:
                if q not in fixed and s%q==0:
                    lower[q]=max(C.valuation(s,q),2 if slot or q%4==3 else 1)
            if prod(sigma(q,h) for q,h in lower.items())>2*prod(q**h for q,h in lower.items()):
                closed[k]=sorted(lower.items())
        out[h]={'pivot':p,'tail':end,'domain':list(map(int,children)),'closed':closed,'remaining':[int(k) for k in children if k not in closed]}
    return {'third_tail':tail,'fourth':out}

if __name__=='__main__': print(json.dumps(replay(),indent=2))
