"""Cold exact arithmetic on g12's original smallest forced axis."""
import json
from math import prod
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'Round7'))
from AutoAbsence import C,Q,PrimeRegistry,child_domain,domain,require,sigma


def replay():
    require(__debug__,'do not use -O')
    raw=json.loads((HERE.parent/'Round4/CompulsoryF18.json').read_bytes())
    require(raw['key']==[7,24] and raw['first']==18 and 18 in domain()[0],'bad anchor')
    p=raw['proof']['pivot']; s={str(p):raw['ecpp'][str(p)]}
    require(PrimeRegistry(s)(p) and sigma(Q,18)%p==0,'unverified second pivot')
    rr=[(7,24),(Q,18)]; scope=child_domain(rr,(19,),p)[0]['12']; z=1254553
    require(C.pc.prime64(z) and sigma(p,12)%z==0,'unverified third pivot')
    ds,tail=child_domain(scope,(19,),z)
    small=[q for q in range(3,1000,2) if C.pc.prime64(q)]
    closures={}; absence={}
    def excess(rows):
        return prod(sigma(p,h) for p,h in rows)>2*prod(p**h for p,h in rows)
    for k,rows in ds.items():
        S=prod(sigma(p,h) for p,h in rows); fixed=dict(rows)
        book={}
        for q in small:
            if q in fixed or S%q==0:
                book[q]=fixed.get(q) or max(C.valuation(S,q),2 if q%4==3 or any(h%2 for h in fixed.values()) else 1)
        exact_low=[(q,min(h,24)) for q,h in book.items()]
        if excess(exact_low):
            closures[k]={'abundant':exact_low}; continue
        # Test optional 3 or 5 by replacing their usual lower valuation with
        # each possible regime. If 3 is exactly square then sigma(3^2)=13.
        if 3 not in book:
            a=[*exact_low,(3,4)]; b=[*exact_low,(3,2)]
            if 13 not in book:
                b.append((13,2 if any(h%2 for h in fixed.values()) else 1))
            if excess(a) and excess(b):
                absence.setdefault(k,{})['3']={'high':a,'square':b}
        if 5 not in book and excess([*exact_low,(5,1)]):
            absence.setdefault(k,{})['5']=[*exact_low,(5,1)]
    return {'key':[7,24],'first':18,'second':12,'pivot':z,'domain':list(map(int,ds)),'bare_tail':tail,
            'closed':closures,'additional_absence':absence,'remaining':[int(k) for k in ds if k not in closures]}

if __name__=='__main__':
    print(json.dumps(replay(),indent=2))
