"""Euler-reserved cut + archived 19/10 atom price, root 7 only."""
from pathlib import Path
import sys;sys.path.insert(0,str(Path(__file__).resolve().parent));from Cut import *
sys.path.insert(0,str(R/'FinalNight2400/PairSeven'));import Emitter as E

def min_multiplier(st,U,rs,ed,head,lin):
 from SevenJoint import maxpart
 p,s,t=7,349667,1229048719;cp=st.rows[p]-C.valuation(st.S,p);ct=st.rows[t]-C.valuation(st.S,t);assert not st.conflict and all(f%2==0 for f in st.rows.values()) and 0<=cp<=486 and 0<=ct<=85 and C.valuation(st.S,s)==1 and lin==s**(st.rows[s]-1);M=p**cp*t**ct;kids=defaultdict(list)
 for a,b in ed:kids[b].append(a)
 @cache
 def fee(z,h):
  best=B+1;f=h+h%2;mx=(p**maxpart(z,p,cp)*t**maxpart(z,t,ct))**2
  for _ in range(head):
   n=z**f
   if max(1,n//mx)>=best:break
   y=C.sigma(z,f);u=C.valuation(y,p);v=C.valuation(y,t)
   if y%19 and y%s and u<=cp and v<=ct:
    cost=max(1,n//(p**u*t**v)**2)*prod(fee(a,C.valuation(y,a)) for a in kids[z] if y%a==0);best=min(best,cost)
   f+=2
  return min(best,max(1,z**f//mx))
 bonus=prod(fee(z,C.valuation(st.D,z)) for z in rs);L=B**10*U;K=(st.X*bonus)**10*M**19
 ans=[]
 for v in range(ct+1):
  tv=t**v;lo=0;hi=cp+1
  while lo<hi:
   u=(lo+hi)//2;m=tv*p**u;Q=2*lin*m-1
   if K*Q**10>L*m**19:lo=u+1
   else:hi=u
  if lo<=cp:ans.append([lo,v])
 return ans

def test(st,rs,ed,head,lin,U):
 assert all(z%4!=1 or (z+1)%lin for z in set(rs)|{a for a,b in ed});opts=min_multiplier(st,U,rs,ed,head,lin);p,s,t=7,349667,1229048719;out=[]
 for u,v in opts:
  # The congruence filter for each tested m remains valid for larger multiples,
  # so floors at the first unpriced u suffice for every larger u at fixed v.
  m=lin*p**u*t**v;value=solve(st,rs,ed,head,lin,m=m);out.append((u,v,len(str(value))-1));
  if value<=B:break
 return out
if __name__=='__main__':
 head=int(sys.argv[1]);U0=E.basic();vs,es,_=donor(7);ss=dict((n,(r,l)) for n,r,l in states(7));scan=json.loads((H/'Scan7Head64.json').read_bytes());arr=[]
 for _,n,_,_ in scan[:int(sys.argv[2])]:
  rows,l=ss[n];st=C.State(rows);rs,ed=graph(st,vs,es,l);res=test(st,rs,ed,head,l,U0);arr.append([n,res]);print(n,min((i[-1] for i in res),default=9999),flush=True)
 (H/'Reserve7.json').write_text(json.dumps(arr))
