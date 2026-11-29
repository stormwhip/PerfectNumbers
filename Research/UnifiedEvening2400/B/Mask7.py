"""7,12: in the yes-3 branch the new packet always covers v3>=2, not merely a tail."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from Seven12 import *
sys.path.insert(0,str(S));from Full48Eight import independently
from VerifyForest import abgt2

def check(j):
    d=json.loads(gzip.decompress((H/f'Mask7-{j}.json.gz').read_bytes()));assert j in [2,6,10] and __debug__;P=prefix(42,j,0);assert d['P']==[list(t) for t in P] and all(str(h) in child_domain(P[:i],(19,),q)[0] for i,(q,h) in enumerate(P) if i);assert abgt2([(7,12),(3,2),(5,1)]);s=C.State(P,present=(3,),absent=(5,),lo={3:2});assert not s.conflict and s.bad==(19,5);r,e,h=d['roots'],d['edges'],d['head'];cc=cache(Recheck(d['ecpp'],{}).prime);assert 3 in r and all(cc(q) for q,h in P);C.validate_forest(s,r,e,h,cc);a=C.Forest(s,r,e,h).lower()[0];b=independently(P,s.bad,r,e,h,(3,),{3:2});assert min(a,b)>B;print('v173=',j,'3 present all; floors',len(str(a))-1,len(str(b))-1,flush=True)
if __name__=='__main__':check(int(sys.argv[1]))
