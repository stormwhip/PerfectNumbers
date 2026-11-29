"""Certify exact v3 rows under Q^42 and v173=j using true roots of sigma(3^h)."""
import sys,json,gzip
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from Mask7 import *

def mask(P):
    from fractions import Fraction
    from math import prod
    s=C.State(P);rs=[q for q in range(3,1000,2) if C.pc.prime64(q) and s.D%q==0]; v=prod(Fraction((q**(h+1)-1)//(q-1),q**h) for q,h in P);out=[]
    for b in range(5,160,2):
        if not C.pc.prime64(b) or b in s.rows or b in rs or b in s.bad:continue
        z=rs+[b]; low=min(v*prod(Fraction((q**(e+1)-1)//(q-1),q**e) for q in z if (e:=(1 if eu==q else 2))) for eu in [None]+[q for q in z if q%4==1]);
        if low>2:out.append(b)
    return tuple(out)

def check(j,k,pr=None):
    assert __debug__;d=json.loads(gzip.decompress((H/'CubeFinal'/f'j{j}k{k}.json.gz').read_bytes()));P=prefix(42,j,0)+[(3,k)];extra=tuple(d.get('absent',(5,))); assert extra in [(5,),mask(P)];bad=(19,)+extra; assert d['P']==[list(t) for t in P] and abgt2([(7,12),(3,2),(5,1)]); s=C.State(P,absent=extra);assert s.bad==bad and not s.conflict and k>0 and k%2==0;r,e,h=d['roots'],d['edges'],d['head'];cc=cache(Recheck(d['ecpp'],{}).prime);assert all(cc(q) for q,h in P); C.validate_forest(s,r,e,h,cc);a=C.Forest(s,r,e,h).lower()[0];b=exact_absence_bound(P,r,e,h,bad,B);assert min(a,b)>B;print('PASS j,k',j,k,'floors',len(str(a))-1,len(str(b))-1,flush=True)
if __name__=='__main__':check(*map(int,sys.argv[1:]))
