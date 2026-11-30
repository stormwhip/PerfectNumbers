"""Re-root a frozen outgoing forest on the *actual* three-row output."""
import sys,json,gzip
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from Heads1148 import *
from functools import cache
@cache
def leaf(f,h,src='F10',extra=()):
    r=K[f];P=[(11,48),(T,f),(r,h)];s=C.State(P);assert not s.conflict;d=json.load(gzip.open(OLD/('Slim/'+src+'.json.gz')));vertices=set(d['roots'])|{y for y,z in d['edges']}|set(extra)|set(P4 if f==4 else ());root=sorted(y for y in vertices if s.D%y==0 and y not in s.rows);seen=set(root);edges=[]
    while True:
        ee=[(y,z) for y,z in d['edges'] if z in seen and y not in seen and y not in s.rows and y not in s.bad];
        if not ee:break
        edges+=ee;seen.update(y for y,z in ee)
    ck=Recheck(d['ecpp'],{});pr=cache(lambda y:pock(y) if y in P4 else ck.prime(y));C.validate_forest(s,root,edges,96,pr);ff=C.Forest(s,root,edges,96,record=True);bound,mark=ff.lower();print('leaf',f,h,src,len(str(bound))-1,len(root),len(edges),flush=True);return bound,list(ff.witness(mark)),(s,root,edges,ff)
if __name__=='__main__':
    sys.set_int_max_str_digits(0);assert __debug__
    for h,extra in ((4,(5,41)),(6,(5279,16633,25229,1427329))):
        b,w,_=leaf(4,h,extra=extra);print('min-path',[(z,f,len(str(c))) for z,f,c in w if len(str(c))>=10],flush=True)
