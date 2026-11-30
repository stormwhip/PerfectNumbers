"""No-three emitter: use an 80-digit bare / 160-digit net ordered small-prime certificate without double-counting."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from OrderCheck import *

def run():
 labels=runord(160);d=241;J=58;M=7**d;C=10**111;cap=10**160
 # Historical P bound can be sharpened (but we keep conservative denominator 2 q^2/(3Y^2)>2).
 assert 2*cap>C*7**J and M>10**97*7**J
 # All real named rows have j<=8. For smaller j the quotient proof independently excludes Euler emission.
 assert all((p+1)%M and v(p*p+p+1)<=4 for p in labels) and 7**5>5101 and 3**5101>B
 U=B//(X*A*(2*M-1));n=0
 for p in labels:
  h=0;z=1;S=1
  while z*p*p<=U:
   h+=2;z*=p*p;S=S*p*p+p+1;j=v(S);assert j<=8
   u=S//7**j;w=(-u)%M;n+=1
   if 0<w<10**97*7**j and u%w==0:
    q=u//w;assert not(q%4==1 and q>=2*M-1 and (q+1)%M==0)
 print('no-three positive emitter s>=241: all j>=',J+1,'named q-emitter candidates absent',n)
from OrderCheck import run as runord
if __name__=='__main__':
 if not __debug__:raise SystemExit('requires assertions')
 run()
