"""Phase 2: actual 3/5/11/13 support truth cube, exact abundance and per-node forbidden-output checks. No writes to frozen phase 1."""
from pathlib import Path
import sys,json,itertools
from math import prod,gcd
from functools import cache
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parent));from Batch import *
SM=(3,5,11,13);HEAD=24
@cache
def cheap(z,f,bad):return all(sig(z,f)%q for q in bad)

def supported(n,pres,absent,mode='plus',head=HEAD,weights=(),extra=(),refine=False,tariffs=(),exactloss=False,owner=False,anon=False,plain=False,floors=None,checkcaps=False):
 rows,T=state_rows()[n];rows=rows+list(extra);st=C.State(rows,present=pres,absent=absent)
 if st.conflict:return 'conflict',None,None
 if mode.startswith(('mask','spec')):
  from EmitGraph import emitgraph
  vs,edges,ck=emitgraph(int(mode[4:]),'special' if mode.startswith('spec') else True)
 elif mode in ('emit','emitplus','trace') or mode.startswith('loop'):
  from EmitGraph import emitgraph
  vs,edges,ck=emitgraph(int(mode[4:]) if mode.startswith('loop') else 'trace' if mode=='trace' else mode=='emitplus')
 elif mode in ('ec','ecplus'):
  from ECGraph import ecgraph
  vs,edges,ck=ecgraph(mode=='ecplus')
 elif mode=='public':
  from Public import public
  vs,edges,ck=public()
 else:vs,edges,ck=inputs(mode)
 rs,ed=graph(st,vs,edges,T);rs=sorted(set(rs)|set(pres)-set(st.rows));rr=set(rs);ed=[(a,b) for a,b in ed if a not in rr]; # re-home any compulsory formerly conditional node
 # vertices currently outside forest yet reachable from a new forced root are also legal. Rebuild BFS with absent and fixed support removed.
 ban=set(st.rows)|set(st.bad);adj=defaultdict(list)
 for a,b in edges:
  if a not in ban and b not in ban:adj[b].append(a)
 labels=set(rs);q=list(rs);ed=[]
 for b in q:
  for a in adj[b]:
   if a not in labels:labels.add(a);q.append(a);ed.append((a,b))
 if owner:
  from GreedyGraph import assign
  ed=assign(rs,edges,ban);labels=set(rs)|{a for a,b in ed}
 C.validate_forest(st,rs,ed,head,ck);assert all(z%4!=1 or (z+1)%T for z in labels);floors=floors or {};assert set(floors)<=set(rs);h0={z:max(1,V(st.D,z),floors.get(z,0)) for z in rs};amin={z:h+h%2 for z,h in h0.items()}
 # mandatory odd target abundance also for all activated children, checked in local alternatives below
 aa=st.S*prod(sig(z,f) for z,f in amin.items());bb=st.X*prod(z**f for z,f in amin.items());
 if aa>2*bb:return 'abund',None,None
 kids=defaultdict(list)
 for a,b in ed:kids[b].append(a)
 cp=486-V(st.S,p);ct=st.rows[t]-V(st.S,t);M=p**cp*t**ct;assert V(st.S,s)==1
 pool=prod(st.rows)*prod(labels);bad=tuple(st.bad)+(s,);U=E.basic();caps=[r**(h+1-V(st.S,r)) for r,h in extra] if checkcaps and extra else []
 @cache
 def opts(z,f):
  y=sig(z,f);a,b,ok=vm(z,f)
  if not ok or not cheap(z,f,bad) or a>cp or b>ct:return None
  if any(y%mod==0 for mod in caps):return None
  hs=[(j,V(y,j)) for j in kids[z] if y%j==0];num,den=aa,bb
  if z in amin:num*=z**amin[z];den*=sig(z,amin[z])
  num*=y;den*=z**f
  for j,h in hs:
   g=h+h%2;num*=sig(j,g);den*=j**g
  if num>2*den:return None
  return y,a,b,hs
 @cache
 def fee(z,h):
  f=h+h%2;best=B+1;mx=(p**maxpart(z,p,cp)*t**maxpart(z,t,ct))**2
  for _ in range(head):
   if max(1,z**f//mx)>=best:break
   r=opts(z,f)
   if r:
    y,a,b,ch=r;best=min(best,max(1,z**f//(p**a*t**b)**2)*prod(fee(j,k) for j,k in ch))
   f+=2
  return min(best,max(1,z**f//mx))
 prem=prod(fee(z,h0[z]) for z in rs);rhs=B**10*U;price=(st.X*prem)**10*M**19;cuts=[];prices=[(19,10,price,rhs)]
 if tariffs:
  from Tariff import loss
  for num,den in tariffs:
   prices.append((num,den,(st.X*prem)**den*M**num,B**den*loss(cp,ct,num,den,tuple(st.bad))))
 if anon:
  from SmoothFee import A
  assert gcd(A,pool)==1 and all(A%r[0] for r in json.loads((HERE/'TariffTable.json').read_bytes()));factorQ=2*T-1;assert all(z not in st.rows or z in (p,s,t) or gcd(A,z)==1 for z in labels)
 for b in range(ct+1):
  tv=t**b;lo=0;hi=cp+1
  while lo<hi:
   a=(lo+hi)//2;m=p**a*tv;Q=2*T*m-1
   fail=any(pr*Q**den>rh*m**num for num,den,pr,rh in prices)
   if fail:lo=a+1
   else:hi=a
  if exactloss and lo<=cp:
   # Fixed residual capacities in a slab, hence original price monotonic within that slab. Starting at lo, losses valid for the entire suffix because ordinary remaining capacities only decrease. Iterate to a fixed point; never assume the sharper bound is monotone as its loss changes.
   from TargetTariff import loss_knap
   while lo<=cp:
    c0=cp-lo;d0=ct-b;uc=loss_knap(c0,d0,2,1,tuple(st.bad));low=lo;high=cp+1
    while low<high:
     a=(low+high)//2;m=p**a*tv;Q=2*T*m-1
     if (st.X*prem)*M**2*Q>B*uc*m**2:low=a+1
     else:high=a
    if low==lo:break
    lo=low
  if anon and lo<=cp:
   # For q outside A remove all A rows and charge their 1/20 premiums beside the disjoint named ones. At fixed b, any positive u has reciprocity. For the zero u also try the exact CRT cofactor certificate first; if it fails retain u=0 (then treating full suffix as open is safe).
   from EulerResidue import ext
   if lo>0 or ext(p,486,pool,T*tv,tuple(st.bad))==A:
    low=lo;high=cp+1
    while low<high:
     a=(low+high)//2;m=p**a*tv;Q=2*T*m-1
     if (price*Q**10)**2*A>(rhs*m**19)**2:low=a+1
     else:high=a
    lo=low
  if lo<=cp:cuts.append((T*p**lo*tv,lo,b))
 if not cuts:return 'price',None,None
 if refine:
  from EulerResidue import ext,minq
  def reserve_row(z,f,m):return ext(z,f,pool,m,tuple(st.bad))
  def qr(m):return minq(m,tuple(st.bad))
 else:
  def qr(m):return 2*m-1
  def reserve_row(z,f,m):return reserve(z,f,pool,m)
 Q=min(qr(m) for m,a,b in cuts);den=2 if weights else 1;weights=set(weights)&labels
 @cache
 def node(z,h):
  f=h+h%2;best=B**den+1;pw=den-(z in weights)
  for _ in range(head):
   basal=z**(f*pw)
   if basal>=best:break
   r=opts(z,f)
   if r:
    y,u,v,ch=r;ext=prod(a for d,Y in blocks(z,f) if (a:=strip_block(Y,pool))<Q);w=basal*ext**den*prod(j**V(y,j) for j in weights if y%j==0)*prod(node(j,k) for j,k in ch);best=min(best,w)
   f+=2
  return min(best,z**(f*pw))
 F=prod(node(z,h0[z]) for z in rs)*prod(z**V(st.S,z) for z in weights);score,coord=min((F*(st.X*qr(m)*prod(reserve_row(z,f,m) for z,f in rows))**den,(a,b)) for m,a,b in cuts)
 if plain:
  Q=B**8 # arbitrary enormous cut still could lose exceptionally huge blocks; all retained output is now counted WITHOUT any extra q.
  node.cache_clear();F=prod(node(z,h0[z]) for z in rs)*prod(z**V(st.S,z) for z in weights);unreserved=F*(st.X*prod(strip_block(sig(z,f),pool) for z,f in rows))**den
  if unreserved>score:score=unreserved;coord='unreserved'
 return ('cut' if score>B**den else 'open'),(len(str(score))-1)//den,coord

def sweep(n,stop=False):
 out={}
 for a in range(16):
  pres=[z for j,z in enumerate(SM) if a>>j&1];absent=[z for z in SM if z not in pres];k,g,co=supported(n,pres,absent);out[str(a)]=[k,g,co]
  if stop and k=='open':break
 return out
if __name__=='__main__':
 assert __debug__;sys.set_int_max_str_digits(0);d=json.loads((H/'Result.json').read_bytes());names=sys.argv[1:] or d['left'];r={}
 for n in names:
  r[n]=sweep(n);left=[a for a,x in r[n].items() if x[0]=='open'];print(n,len(left),left,flush=True)
 (HERE/('SupportAll.json' if len(names)==402 else 'SupportPilot.json')).write_text(json.dumps(r))
