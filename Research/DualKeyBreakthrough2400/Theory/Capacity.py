"""Budget-aware internal reserve, separately for multiplicity and each block."""
from pathlib import Path
from functools import cache
from math import gcd
import json,sys
H=Path(__file__).resolve().parent;sys.path[:0]=[str(H),str(H.parents[1]/'Conserved2400'/'D')]
from Joint import lifts,p,s,A,C,X,product,vc
from Internal import rt
R=10**11+1

def audit(f,cap=300000,box_mode=False,cross_mode=False,section=(0,1)): 
 from ReciprocalBox import box
 from Crossing import cross
 cases=[];queries=0;defer=[];stats=[0,0,0]
 @cache
 def mx(m,E,G):
  # An integer upper bound suffices for an exhaustive exclusion.  For 156/155 etc.
  # use m*(ceil(m^(1/155))) instead of a costly deep Newton root on m^156.
  n,j=divmod(G,E)
  return m**n*(rt(m**j,E)+1) if j else m**n
 def check(u,m,h):
  nonlocal queries
  if m==1:return
  for bucket,c in [(2,1),(1,2)]:
   # If c==1 reserve at most h/(2f); if c>=2 at most h/f. As in frozen Internal.py.
   E=20*h*(f*bucket-1);G=39*f*bucket;gg=gcd(E,G);E//=gg;G//=gg
   for Z,l in [(A,269),(C,103)]:
    M=2*l*m;v=1+2*l*((u-1)*pow(2*l,-1,m)%m);lo=R+(v-R)%M
    if lo**c*R>Z or (lo.bit_length()-1)*E>=G*m.bit_length():continue
    hi=min(rt(Z//R,c),mx(m,E,G));
    if lo>hi:continue
    r0=Z*pow(v,-c,M)%M
    ka=max(R,(Z+hi**c-1)//hi**c);kb=Z//lo**c;ka+=(r0-ka)%M
    n=(hi-lo)//M+1;nk=max(0,(kb-ka)//M+1);queries+=1
    if cross_mode and min(n,nk)>200:
     cross(Z,c,M,v,lo,hi,R,stats);cases.append(0);continue
    if box_mode and min(n,nk)>200:
     box(Z,c,M,v,lo,hi,R,stats);cases.append(0);continue
    if min(n,nk)>cap:defer.append((l,c,h,str(m),str(v),str(lo),str(hi),n,nk));continue
    if nk<n:
     for k in range(ka,kb+1,M):
      if Z%k==0:
       y=rt(Z//k,c);assert not(y**c*k==Z and lo<=y<=hi and y%M==v)
    else:
     for y in range(lo,hi+1,M):assert Z%y**c
    cases.append(min(n,nk))
 for ix,(t,xs) in enumerate([(1,[0]),*lifts(p,3,268)]):
  if ix%section[1]!=section[0]:continue
  for z,ys in vc:
   m=t*z;inv=pow(t,-1,z)
   for x,y in product(xs,ys):check(x+t*((y-x)*inv%z),m,2)
 for t,o,k in ([(p,5,268),(p,15,268),(s,269,101),(s,807,101)] if section[0]==0 else []):
  if R**(20*(o-3)*(f-1))>=t**(k*39*f):continue
  for m,rr in lifts(t,o,k):
   for r in rr:check(r,m,o-3)
 assert all(3**(20*(t-1)*(f-1))>=t**(39*f) for t in (p,s))
 result=dict(f=f,queries=queries,completed=len(cases),tested=sum(cases),deferred=defer)
 if box_mode:result['affine_boxes,trials,empty']=stats
 if cross_mode:result['empty_boxes,linear_forms,_']=stats
 return result
if __name__=='__main__':
 assert __debug__;f=int(sys.argv[1]);z=audit(f,box_mode='--boxes' in sys.argv,cross_mode='--cross' in sys.argv);print({k:(len(v) if k=='deferred' else v) for k,v in z.items()},flush=True);print('max misses',[(a[0],a[1],a[2],len(a[3]),min(a[-2:])) for a in sorted(z['deferred'],key=lambda a:-min(a[-2:]))[:5]])
 path=H/f'Capacity{f}.json'
 if '--record' in sys.argv:assert not z['deferred'];path.write_text(json.dumps(z,indent=1)+'\n',encoding='utf8')
 elif path.exists():assert json.loads(path.read_bytes())==z or ('--cross' in sys.argv and json.loads(path.read_bytes())['completed']==z['completed'] and not z['deferred'])
 else:assert not z['deferred'], 'research only: unresolved windows cannot establish a reserve'
