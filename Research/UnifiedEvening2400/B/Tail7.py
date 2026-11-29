"""Report the first even 3-valuation whose entire upward tail is certified."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from Mask7 import *

def run(j):
    assert __debug__ and j in [2,6,10];d=json.loads(gzip.decompress((H/f'Tail7-{j}.json.gz').read_bytes()));P=prefix(42,j,0);a=d['lo'];assert a>=2 and a%2==0 and d['P']==[list(x) for x in P];assert all(str(h) in child_domain(P[:i],(19,),q)[0] for i,(q,h) in enumerate(P) if i);assert abgt2([(7,12),(3,2),(5,1)]);s=C.State(P,present=(3,),absent=(5,),lo={3:a});cc=cache(Recheck(d['ecpp'],{}).prime);assert not s.conflict and s.bad==(19,5) and all(cc(q) for q,h in P);r,e,h=d['roots'],d['edges'],d['head'];assert 3 in r; C.validate_forest(s,r,e,h,cc);m=C.Forest(s,r,e,h).lower()[0];n=independently(P,s.bad,r,e,h,(3,),{3:a}); assert min(m,n)>B;print('PASS v173=',j,'all v3>=',a,'floors',len(str(m))-1,len(str(n))-1,flush=True)
if __name__=='__main__':run(int(sys.argv[1]))
