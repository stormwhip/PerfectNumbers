"""Certified child owners for 5,7-cyclotomic secondary blocks; finite typed cover."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));import R6X2Split as M
from R6X2Split import *
Q5=7910796206017228632274498624383587
Q7=1759858563294739432757099763162394019028168199
QE=29945825955075517410971
B2={Q5:[(749002611795203852623,1)],749002611795203852623:[(5820570179164171,1)],Q7:[(2502451505390707385831243,1)],2502451505390707385831243:[(303955334812919899,1)],QE:[(237536921159633,1)]}
def boot():
 K.EXBOOK.update(B2);r,a,h,g=ready();h=tuple(sorted(set(h)|{Q5,Q7,QE,346147,36079829281,38096497489,2563874945841061,14051617273,14713,89563,2692381501,19396829,1839265391}));assert all(O.owner_registry()(q) for q in h)
 assert R.C.sigma(P5,1)==2*3*101*1471*Q5 and R.C.sigma(P7,2)==3*38096497489*2563874945841061*Q7;return r,a,h,g

def check(e,hs):
 r,a,h,g=boot();assert e in a['open'];r[P]=e;s=S+[P,e];q=max(q for d,qs in g.items() if (e+1)%d==0 for q in qs)
 for j in hs:
  d=exact_split(r,q,E.split(r,q));assert j in d['spectrum'];r[q]=j;s+=[q,j];D=E.state(r)[2];q=max(x for x in h if D%x==0)
 return node(r,s,q,h)
if __name__=='__main__':print(json.dumps(check(int(sys.argv[1]),list(map(int,sys.argv[2:])))))
