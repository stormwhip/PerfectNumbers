"""Native delta: a shared root forest is transplanted below each actual t valuation."""
import sys,json,gzip
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from Whole import *
from First18 import child_domain
T=100641220283951395639601683

def check(f,book=None):
    assert __debug__ and f in [2,4,8,10,12,16,18,22,28,30];suf=H/'Slim';d=json.loads(gzip.decompress((suf/f'F{f}.json.gz').read_bytes()));P=[(11,48),(T,f)];s=C.State(P);assert s.bad==(19,7) and not s.conflict and d['P']==[list(t) for t in P];dom,tail=child_domain(P[:1],s.bad,T);assert str(f) in dom and len(dom)==19 and tail==90
    r,e,h=d['roots'],d['edges'],d['head']; assert h<=1024; cc=cache(Recheck(d['ecpp'],{}).prime);assert cc(T);C.validate_forest(s,r,e,h,cc);m=C.Forest(s,r,e,h).lower()[0];n=exact_absence_bound(P,r,e,h,s.bad,B);assert min(m,n)>B;print('11,48 f=',f,len(e),'floors',len(str(m))-1,len(str(n))-1,flush=True)
if __name__=='__main__':check(int(sys.argv[1]))
