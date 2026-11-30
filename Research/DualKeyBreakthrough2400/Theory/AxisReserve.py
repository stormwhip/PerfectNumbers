"""Use maximal established anonymous reserve on surviving high single axes (root price rounded up)."""
from pathlib import Path
import sys,json
from functools import cache
from math import gcd
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from RealAxis import banks,getk,X,D,A,p,s,B,Transfer,root,Y,lifted

def run(f):
 E=f*20//gcd(f,20);gs=banks(39,20);out={}
 @cache
 def U(u,v):return (1<<((getk(gs,u,v)+15)//16))**(E//20)
 @cache
 def limit(fin,UU,tax):
    base=B**E*UU//((X*tax)**E*fin**(39*E//20)*D**(E//f));return root(base,5*(E//f)*(f-1)),root(base,5*E)
 for t,z,end,cap in [(p,s,19,101),(s,p,8,268)]:
  rows={};out[str(t)]=rows
  lifts=[(zz,r,k) for sg in (1,-1) for k,(zz,rr) in enumerate(lifted(z,sg,cap),1) for r in rr]
  for h in range(1,end+1):
   m=t**h;base=2*m-1;per=4*m;u=268-h*(t==p);v=101-h*(t==s)
   def tax(q):return 10**42 if q>10**8 else 10**18 if q>=200197 else 1
   nine=(X*tax(base))**E*D**(E//f)*base**(9*(E//f)*(f-1)-39*E//20)*(Y//m)**(39*E//20)> B**E*U(u,v)*(10*z*z)**(39*E//20)
   def scan(q,step,zz,k):
    uu=U(u-k*(z==p),v-k*(z==s));fin=Y//(m*zz)
    for _ in range(300):
     hi,ext=limit(fin,uu,tax(q))
     if q>hi:return True
     if q<=ext or D%q==0:
      if gcd((q+1)//(2*m),7*11*19*t*z)==1 and all(q==a or q%a for a in Transfer.SMALL) and pow(2,q-1,q)==1 and all(sum(pow(q,i,a) for i in range(6))%a for a in (7,11,19)):return False
     q+=step
    return False
   five=scan(base,per,1,0) and all(scan(base+per*((r-base)*pow(per,-1,zz)%zz),per*zz,zz,k) for zz,r,k in lifts)
   rows[str(h)]=[five,nine]
  print(t,rows,flush=True)
 return dict(f=f,rows=out)
if __name__=='__main__':
 assert __debug__;f=int(sys.argv[1]);z=run(f);g=H/f'AxisReserve{f}.json'
 if '--record' in sys.argv:
  assert not json.loads((H/f'Capacity{f}.json').read_bytes())['deferred'];g.write_text(json.dumps(z,separators=(',',':'))+'\n',encoding='utf8')
 elif '--explore' not in sys.argv:assert z==json.loads(g.read_bytes())
