"""Partial f2.h10 proof: one exact child of the certified factor 467187333647."""
from hashlib import sha256
import json,runpy,sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
R=HERE.parents[2]
sys.path[:0]=[str(HERE.parent),str(R/'AstraFinalAfternoon2400/Overnight7ThirtyFour')]
from Recheck import C,B,exact_absence_bound,prime64
PARENT=runpy.run_path(str(HERE.parent/'Replay.py'))
kids,T,SECOND,load_registry,cases=(PARENT[k] for k in ('kids','T','SECOND','load_registry','cases'))

P=467187333647
ROOTS=(89,199,397,87517,2397555791695021)


def verify():
    if not __debug__:raise ValueError('frozen helpers require assertions')
    reg=load_registry(HERE.parent/'Registry.json');_,_,_,rem=cases(reg)
    assert (2,10) in rem and not (HERE.parent/'Certificates'/'F2_10.v22').exists()
    prefix=[(19,30),(T,2),(SECOND[2],10)]
    forced=C.sigma(SECOND[2],10)
    assert all(prime64(q) and C.valuation(forced,q)==1 for q in (89,P,2397555791695021))
    dom,tail=kids(prefix,P)
    assert dom==list(range(2,33,2)) and tail==68
    rows=prefix+[(P,32)];s=C.State(rows)
    C.validate_forest(s,ROOTS,[],56,prime64)
    v=C.Forest(s,ROOTS,[],56).lower()[0]
    w=exact_absence_bound(rows,ROOTS,[],56,(),B)
    assert v==w and v>B and len(str(v))-1==2404
    return {'status':'OPEN','key':[19,30],'first':2,'second':10,'pivot':P,
            'bare_tail':tail,'closed':[32],'remaining':[i for i in dom if i!=32],
            'strict_floor':len(str(v))-1,'bound_sha256':sha256(str(v).encode('ascii')).hexdigest()}


if __name__=='__main__':
    print(json.dumps(verify(),sort_keys=True))
