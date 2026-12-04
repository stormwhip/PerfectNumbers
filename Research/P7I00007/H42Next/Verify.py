"""Full h42 closure. Replay on stock Python -I -S -B Verify.py [--write]."""
import json,sys
from math import gcd,prod,isqrt
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));import Solve as F
P,T,X,B=F.P,F.T,F.X,F.B;Y=178531

def run():
 assert __debug__
 sys.path.insert(0,str(H.parent));import Windows as W
 w=W.calculate()['42'];assert w['windows']=={str(i):[1] for i in range(32,42)} and F.prime64(Y)
 assert (7**19-1)*13*31>2*(7-1)*7**18*9*25
 # Windows weight12 has at most one rational rebate. All forest nodes in the pure proof must be P-nonsuppliers.
 st=F.setup((),19); _,_,_,roots,ch,_,_,_,_=st;nodes=roots|{c for cs in ch.values() for c in cs};assert all(pow(z,247,P)!=1 for z in nodes)
 small={}
 for i in range(32,35):
  v=F.price(st,19,i,True)[0]*P**(12*(41-i))*w['U_denominator']//w['U_numerator'];assert v>B;small[i]=len(str(v))-1
 Q=2*P**35-1;e=2;D=F.D;assert D%T==0 and (D//T)%T and gcd(D,2*X)==1
 while X*Q*(D//T)*T**e<=B:e+=2
 endT=e;assert endT==50
 # From section where T^10||N : prior σ(T^10)<Q. Y occurs once and q is exterior.
 S=F.sig(T,10);base=X*T**10;d=D*S//gcd(D*S,2*base);assert F.sig(T,10)<Q and d%Y==0 and (d//Y)%Y and gcd(d,base)==1
 e=2
 while base*Q*(d//Y)*Y**e<=B:e+=2
 endY=e;assert endY==104
 # Last parity surcharge: C coprime to EVERY OTHER component of the exact-prefix sigma.
 C=F.sig(Y,16);assert C%17 and gcd(C,F.D*F.sig(T,10)*X*T*Y)==1 and C<Q and isqrt(C)**2!=C
 assert all(C%x for x in range(35,10**8+1,34));hits=[];log=[]
 for i in range(35,42):
  for e in range(2,endT,2):
   bn=19;ex=((T,e),);st=F.setup(ex,bn);v=F.price(st,bn,i)[0]
   if v>B:continue
   for ban in (57,95):
    st=F.setup(ex,ban);v=F.price(st,ban,i)[0]
    if v>B:continue
    hits.append((i,e,ban));assert i==35 and e==10
    for a in range(2,endY,2):
     st=F.setup(ex+((Y,a),),ban);v=F.price(st,ban,i)[0]
     if v>B:continue
     assert a==16 and st[2]%C==0 and gcd(st[2]//C,C)==1
     roots,ch=st[3],st[4];nodes=roots|{c for cs in ch.values() for c in cs};assert gcd(C,prod(nodes))==1
     # C contains some prime c to an odd exponent. Dividing other row outputs (which
     # are stripped of every prime of C) cannot pay its one extra ordinary copy.
     assert v*10**8>B;log.append([i,e,ban,a,len(str(v))-1,len(str(v*10**8))-1]);
 assert hits==[(35,10,57),(35,10,95)] and len(log)==2
 return dict(low=small,euler_windows=list(range(32,42)),first_even_T_tail=endT,first_even_Y_tail=endY,precision=log)
if __name__=='__main__':
 d=run();p=H/'Result.json';print(d)
 if sys.argv[1:]==['--write']:p.write_text(json.dumps(d,separators=(',',':'))+'\n')
 else:assert not sys.argv[1:] and json.loads(json.dumps(d))==json.loads(p.read_bytes())
