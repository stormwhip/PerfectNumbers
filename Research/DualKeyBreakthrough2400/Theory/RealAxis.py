"""Single positive axis. Use full fifth-power supply from the OTHER target, not its q+1 coordinate."""
from pathlib import Path
import sys,json
from functools import cache
from math import gcd
H=Path(__file__).resolve().parent;OLD=H.parents[1]/'Conserved2400/D';sys.path.insert(0,str(OLD))
from Summary import banks,getk,X,D,A,p,s,B,Transfer,root
from Axes import lifted
sys.path.insert(0,str(H));from PowerCofactor import root
Y=p**268*s**101

@cache
def lim(U,fin,a,premium,ext):
    F=B**20*U//((X*premium)**20*fin**39)
    return root(F//D,20*a) if ext else root(F//D,19*a)

def run():
 gs=banks(39,20); out={}
 @cache
 def U(u,v):return 1<<((getk(gs,u,v)+15)//16)
 for t,z,end,cap in [(p,s,21,101),(s,p,9,268)]:
  rows={};out[str(t)]=rows
  for h in range(1,end+1):
   m=t**h;start=2*m-1;per=4*m
   u=268-h*(t==p);v=101-h*(t==s)
   # For alpha>=9 all zero-coordinate flows bounded by m*z^2*q*(alpha+1) (frozen Nielsen).
   # Full reserve costs q^(19 alpha/20). Test alpha=9; increments of four absorb the length ratio.
   k=U(u,v);pr=10**42 if start>10**8 else 10**18 if start>=200197 else 1
   nine=(X*pr)**20*D*start**(171-39)*(Y//m)**39 > B**20*k*(10*z*z)**39
   def search(Q,period,zz):
    k=zval[zz];kk=U(u-k*(z==p),v-k*(z==s));fin=Y//(m*zz)
    for it in range(300):
     pr=10**42 if Q>10**8 else 10**18 if Q>=200197 else 1
     inner=lim(kk,fin,5,pr,False);ext=lim(kk,fin,5,pr,True)
     if Q>inner:return True
     if Q<=ext or D%Q==0:
      if gcd((Q+1)//(2*m),7*11*19*t*z)==1 and all(Q==a or Q%a for a in Transfer.SMALL) and pow(2,Q-1,Q)==1:
       if all(sum(pow(Q,i,a) for i in range(6))%a for a in (7,11,19)):return False
     Q+=period
    return False
   zval={z**k:k for k in range(cap+1)}
   five=search(start,per,1) and all(search(start+per*((r-start)*pow(per,-1,zz)%zz),per*zz,zz) for sg in [1,-1] for zz,rs in lifted(z,sg,cap) for r in rs)
   rows[str(h)]=[five,nine]
  print(t,rows,flush=True)
 return out
if __name__=='__main__':
 assert __debug__;z=run();f=H/'RealAxis.json'
 if '--record' in sys.argv:f.write_text(json.dumps(z,indent=1)+'\n',encoding='utf8')
 else:assert z==json.loads(f.read_bytes())
