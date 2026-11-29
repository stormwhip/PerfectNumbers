import sys,json,gzip
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Seven12 import H,C,Recheck,cache,B,exact_absence_bound,child_domain
T=77192844961

def check(f):
    assert __debug__;P=[(7,34),(T,f)];s=C.State(P);d=json.loads(gzip.decompress((H/f'More34-{f}.json.gz').read_bytes()));assert d['P']==[list(x) for x in P] and str(f) in child_domain(P[:1],(19,),T)[0] and s.bad==(19,);r,e,h=d['roots'],d['edges'],d['head']; cc=cache(Recheck(d['ecpp'],{}).prime);C.validate_forest(s,r,e,h,cc);a=C.Forest(s,r,e,h).lower()[0];b=exact_absence_bound(P,r,e,h,(19,),B);print(f,len(r),len(e),len(str(a))-1,len(str(b))-1,flush=True);assert min(a,b)>B
if __name__=='__main__':check(int(sys.argv[1]))
