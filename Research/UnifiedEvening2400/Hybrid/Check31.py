"""Portable candidate-independent proof arithmetic for the new root-31 forests."""
import sys,json,gzip
from pathlib import Path
from functools import cache
H=Path(__file__).resolve().parent;A=H.parents[1]/'AstraFinalAfternoon2400';sys.path.insert(0,str(A/'Overnight7ThirtyFour'))
from Recheck import C,B,Recheck,exact_absence_bound,child_domain

def run(data):
    assert __debug__;pr=cache(Recheck(data['ecpp'],{}).prime);cases,tail=child_domain([(31,2)],(19,7,11),331);assert tail==952 and len(cases)==143;seen=set();need=set()
    for tr in data['trees']:
        rows=list(map(tuple,tr['rows']));assert len(rows)==2 and rows[0]==(31,2) and rows[1][0]==331;f=rows[1][1];assert list(map(tuple,cases[str(f)]))==rows and f not in seen;seen.add(f)
        st=C.State(rows);assert not st.conflict and st.bad==(19,7,11) or (not st.conflict and set(st.bad)=={7,11,19});r=tr['roots'];e=list(map(tuple,tr['owners']));h=tr['head'];C.validate_forest(st,r,e,h,pr)
        need.update(str(p) for p in set(r)|{x for x,y in e} if p>=2**64)
        a=C.Forest(st,r,e,h).lower()[0];b=exact_absence_bound(rows,r,e,h,(19,7,11),B);assert min(a,b)>B and len(str(min(a,b)))-1==tr['floor'];print('31,2',f,len(r),len(e),tr['floor'],flush=True)
    assert seen=={172,280} and set(data['ecpp'])==need
if __name__=='__main__':run(json.loads(gzip.decompress((H/'StatesV2-31.json.gz').read_bytes())))
