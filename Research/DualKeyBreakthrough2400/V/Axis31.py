"""For each actually removed axis coordinate rederive all possible exact-fifth CRT heads via a primitive cube root, pure powers for cutoff."""
from pathlib import Path
from math import gcd,isqrt
import sys
v=Path(__file__).resolve().parent;old=v.parents[1]/'Conserved2400/D';sys.path.insert(0,str(old));from Summary import banks,getk
P,S=31,3229;B=10**2400;X=P**268*S**102;Y=X//S;D=((P**269-1)//30//S)*((S**103-1)//3228);sm=[r for r in range(3,2000,2) if all(r%j for j in range(2,isqrt(r)+1))];gs=banks(39,20)
def run(t,h,z,cap):
 m=t**h;Q=2*m-1;assert Q>10**8;left=(X*10**42)**20*(Y//m)**39;U=lambda k:1<<((getk(gs,268-h*(t==P)-k*(z==P),101-h*(t==S)-k*(z==S))+15)//16)
 assert left*D*Q**132>B**20*U(0)*(10*z*z)**39
 rr=next(i for i in range(2,z) if (i*i+i+1)%z==0);w=1;ct=0
 for k in range(cap+1):
  if k:
   if k>1:rr=pow(rr,z,w*z)  # Frobenius lifts the primitive cube root while preserving its mod-z orientation
   w*=z;assert (rr*rr+rr+1)%w==0
  rs={rr%w,(-rr)%w,(rr*rr)%w,(-rr*rr)%w};coef=(X*10**42)**20*(Y//(m*w))**39*D;bound=B**20*U(k)
  for r in rs:
   # Solve in quotient coordinates q=r+w*a = Q mod 4m; least solution >=Q
   q=r+w*((Q-r)*pow(w,-1,4*m)%(4*m));q+=max(0,(Q-q+4*m*w-1)//(4*m*w))*4*m*w
   while coef*q**95<=bound:
    ct+=1;n=(q+1)//(2*m)
    assert gcd(n,7*11*19*t*z)>1 or (D%q and coef*q**100>bound) or any(q%d==0 for d in sm) or pow(2,q-1,q)!=1 or any((q**6-1)//(q-1)%d==0 for d in (7,11,19));q+=4*m*w
 print('axis',t,h,'checked fifth-power subthreshold heads',ct)
if __name__=='__main__':
 for t,h,z,c in ((P,20,S,101),(P,21,S,101),(S,9,P,268)):run(t,h,z,c)
