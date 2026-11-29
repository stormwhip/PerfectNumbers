"""Replay the additional 7,34 / t^18 forest against frozen parents, offline."""
import sys,json,gzip
from pathlib import Path
from functools import cache
H=Path(__file__).resolve().parent
O=H.parents[1]/'AstraFinalAfternoon2400/Overnight7ThirtyFour'
sys.path.insert(0,str(O))
from Recheck import C,B,exact_absence_bound,Recheck,child_domain,exact_state,T

def inputs():
    old=json.loads(gzip.decompress((O/'Sealed7x34v2.json.gz').read_bytes()))
    tree=json.loads((O/'Work/Best18.json').read_bytes()); assert tree['f']==18
    return old,tree

def replay():
    assert __debug__
    old,tr=inputs(); assert 18 in old['open']
    delta=json.loads((H/'ExtraChains.json').read_bytes()); assert not delta.keys()&old['ecpp'].keys()
    ck=Recheck(old['ecpp']|delta,old['pocklington']); pr=cache(ck.prime)
    cases,tail=child_domain([(7,34)],(19,),T); assert len(cases)==78 and tail==217
    P=cases['18']; s=C.State(P); assert s.bad==(19,) and not s.conflict
    r,e,h=(tr[k] for k in ('roots','owners','head')); C.validate_forest(s,r,e,h,pr)
    a=C.Forest(s,r,e,h).lower()[0]; b=exact_absence_bound(P,r,e,h,(19,),B)
    print('first=18 roots/edges/head',len(r),len(e),h,'floors',len(str(a))-1,len(str(b))-1,flush=True); assert min(a,b)>B
    print('OPEN after accepted v2 + this fiber:',sorted(set(old['open'])-{18}))
if __name__=='__main__': replay()
