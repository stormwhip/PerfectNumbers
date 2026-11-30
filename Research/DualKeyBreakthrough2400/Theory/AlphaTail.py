"""Origin: cap all Euler exponents by treating q<1000 exactly and a uniform large-q tail."""
from pathlib import Path
from math import gcd
import sys,json
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from RealAxis import banks,getk,X,D,A,p,s,B,Transfer,root,Y
from functools import cache

def run(f,lim=1000):
 gs=banks(39,20);E=f*20//gcd(f,20)
 @cache
 def U(i,j):return 1<<(((getk(gs,268-i,101-j)+15)//16)*(E//20))
 cap=max(k for k in range(1,2400,4) if X*5**k<=B);assert X*5**(cap+4)>B
 # For q≥1001 and alpha high: each of the two targets can absorb at most z² q times its length part by Nielsen.
 # Multiply LTE length parts just once: both coprime, together | alpha+1. q^19a/20 becomes q^(a(f-1)/f).
 low=next(a for a in range(5,cap+1,4) if 1001**(a*(f-1)*(E//f)-2*39*E//20)*D**(E//f)*X**E*Y**(39*E//20)>B**E*U(0,0)*(p*p*s*s*(a+1))**(39*E//20))
 # all q under this tail must be <10^1000 for the Nielsen estimate, directly from X q^a <= B.
 assert X*10**(1000*low)>B; print('q>1000 uniform at',low,flush=True)
 # For low q apply the naked necessary bound first, postponing expensive large powers until other tests needed.
 from math import isqrt
 out={}
 for q in range(5,lim+1,4):
  if any(q%j==0 for j in range(2,isqrt(q)+1)) or gcd(q+1,p*s)>1 or q in (p,s,7,11,19):continue
  assert D%q;live=[];qa=q
  for a in range(1,cap+1,4):
   if X*qa>B:break
   sig=(qa*q-1)//(q-1);i=j=0
   while sig%p==0:sig//=p;i+=1
   while sig%s==0:sig//=s;j+=1
   if gcd(sig,7*11*19)==1 and i<=268 and j<=101:
    # root instead of exponentiating the large q^a value to E at every allowed alpha
    bound=qlim(f,E,i,j,U(i,j));
    if qa<=bound:live.append(a)
   qa*=q**4
  out[str(q)]=live
 assert all(gcd(7*11*19,p**2*s**2)==1 for _ in (0,));return dict(reserve=f,large_q_cut=low,small_q_live=out,alpha_le=max(low-4,max(max(z,default=0) for z in out.values())))
@cache
def qlim(f,E,i,j,U):return root(B**E*U//(X**E*D**(E//f)*(Y//(p**i*s**j))**(39*E//20)),E)
if __name__=='__main__':
 assert __debug__;f=int(sys.argv[1]);z=run(f);file=H/f'AlphaTail{f}.json'
 if '--record' in sys.argv:assert not json.loads((H/f'Capacity{f}.json').read_bytes())['deferred'];file.write_text(json.dumps(z,separators=(',',':'))+'\n',encoding='utf8')
 else:assert z==json.loads(file.read_bytes())
 print('all origin Euler indices <=',z['alpha_le'])
