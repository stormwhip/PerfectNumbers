"""Replay the sealed grid overlay; no factor hints, WSL or search needed."""
from pathlib import Path
import sys;H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from Verify import *
from Joint import mdl

def domain(rows,z):
 st=C.State(rows);v=C.valuation(st.D,z);assert v>0;tail=st.base//z**v;out=[];f=v
 while tail*z**f<=B:
  if f%2==0:
   n=C.State(rows+[(z,f)])
   if not n.conflict and n.base<=B and n.S<=2*n.X:out.append(f)
  f+=1
 return out

def check(pack,rem,P=p,E=e,S=s,T=t,mode19=True,partial=None):
 seen,prime=loadbook(pack);done=set();stats={'plain':0,'joint':0,'split':0};partial_cells=set();holes={k:{} for k in pack['cases']}
 def one(rows,n,i,j):
  st=C.State(rows);assert not st.conflict and st.base<=B and not st.fixed_euler; lin=t**(j-1) if mode19 else S**(i-1); mt=t if mode19 else S;assert C.valuation(st.S,mt)==1
  if 'z' in n:
   z=n['z'];assert prime(z) and z not in st.rows and z not in st.bad and st.D%z==0 and (z%4!=1 or (z+1)%lin);ds=domain(rows,z);un=[]
   if 'OPEN' in n:
    assert partial is not None and f'{i},{j}' in partial and mode19;un=n['OPEN'];assert un and un==sorted(set(un)) and set(un)<=set(ds);partial_cells.add((i,j));path='/'.join(str(a)+':'+str(b) for a,b in rows[3:]);holes[f'{i},{j}'][path]={'z':z,'open':un}
   assert {str(f) for f in ds if f not in un}==set(n['child']);stats['split']+=1
   for f in ds:
    if f not in un:one(rows+[(z,f)],n['child'][str(f)],i,j)
   return
  rr,ed,h=n['roots'],n['owners'],n['head']; C.validate_forest(st,rr,ed,h,prime); vs=set(rr)|{c for c,z in ed};assert all(z%4!=1 or (z+1)%lin for z in vs)
  if n['kind']=='joint':
   if mode19:assert mdl(i,j,n,rows)[0]
   else:
    assert len(rows)==3
    from SevenJoint import prove
    assert prove(i,j,n)
   stats['joint']+=1;return
  assert n['kind']=='plain';st.fixed_euler=True;a=C.Forest(st,rr,ed,h).lower()[0];assert a>B
  if not st.bad:assert rec(rows,rr,ed,h)==a
  else:assert ordinary7(rows,rr,ed,h)==a
  stats['plain']+=1
 for k,n in pack['cases'].items():
  i,j=map(int,k.split(','));assert (i,j) in rem and (i,j) not in done;one([(P,E),(S,i),(T,j)],n,i,j)
  if (i,j) not in partial_cells:done.add((i,j))
 if partial is not None:assert holes==partial
 assert seen==set(pack['ecpp']);print('verified',P,E,'new',len(done),'nodes',stats,'ECPP',len(seen),'left',len(rem-done),flush=True);return rem-done

def ordinary7(rows,roots,owners,head):
 X=prod(q**k for q,k in rows);raw=prod(G(q,k) for q,k in rows);D=raw//gcd(raw,X);pool=X*D*prod(q for q,z in owners);kids={q:[] for q in [*roots,*(q for q,z in owners)]};ban=prod(C.ORDER[:C.ORDER.index(7)]);assert ban==19
 for q,z in owners:kids[z].append(q)
 @cache
 def node(z,h):
  a=h+h%2;best=B+1;idx=0
  while idx<head and z**a<best:
   y=G(z,a)
   if gcd(y,ban)==1:
    rem=y
    while (g:=gcd(rem,pool))>1:rem//=g
    best=min(best,z**a*rem*prod(node(q,C.valuation(y,q)) for q in kids[z] if y%q==0));idx+=1
   a+=2
  return min(best,z**a)
 return X*(D//prod(z**C.valuation(D,z) for z in roots))*prod(node(z,C.valuation(D,z)) for z in roots)

def run(n):
 assert __debug__
 if n==19:
  rem=verify();data=json.load(gzip.open(H/'Grid19.json.gz'));return check(data,rem)
 assert n==7;sys.path.insert(0,str(R/'FinalNight2400/PairSeven'));import Emitter as E7;live,c,remaining=E7.check();assert (len(live),len(c),len(remaining))==(1517,905,612);data=json.load(gzip.open(H/'Grid7.json.gz'));return check(data,set(remaining),E7.p,E7.e,E7.s,E7.t,False)
if __name__=='__main__':
 for n in map(int,sys.argv[1:] or ['19','7']):print('OPEN',n,sorted(run(n)),flush=True)
