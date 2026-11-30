"""Weighted integral cut relaxation; exact integer comparisons only."""
from pathlib import Path
from functools import cache
from math import prod,gcd,isqrt
from collections import defaultdict
import gzip,json,sys
H=Path(__file__).resolve().parent; R=H.parents[2]; U=R/'UnifiedEvening2400';sys.path[:0]=[str(U/'TwoPivots')];from Verify import C,loadbook,B

def strip(n,m):
 while (g:=gcd(n,m))>1:n//=g
 return n

def donor(p):
 if p==7:
  d=json.load(gzip.open(U/'TwoPivots/Grid7.json.gz'));trees=[(v['roots'],v['owners']) for v in d['cases'].values() if 'roots' in v];cert=d['ecpp']
 else:
  d=json.load(gzip.open(U/'A/PackedEven432.json.gz'));trees=[(v['roots'],v['edges']) for v in d['trees'].values()];cert=d['certs']
 verts=set();edge=set()
 for rs,es in trees:verts.update(rs);edge.update(map(tuple,es))
 for a,b in edge:verts.update((a,b))
 return sorted(verts),sorted(edge),cert

def graph(st,vs,edges,lin):
 ban=set(st.rows)|set(st.bad);qok=lambda z: not (z%4==1 and (z+1)%lin==0 and not st.fixed_euler)
 rs=[z for z in vs if z not in ban and st.D%z==0];kids=defaultdict(list)
 for a,b in edges:
  if a not in ban and b not in ban:kids[b].append(a)
 seen=set(rs);owners=[];queue=rs[:];i=0
 while i<len(queue):
  b=queue[i];i+=1
  for a in kids[b]:
   if a not in seen:seen.add(a);owners.append((a,b));queue.append(a)
 return rs,owners

@cache
def blocks(z,f):
 div={1:z-1};out=[]
 for d in range(2,f+2):
  if (f+1)%d==0:
   a=(z**d-1)//prod(y for j,y in div.items() if d%j==0);div[d]=a
   if d==2:a//=2
   out.append((d,a))
 return out

def reserve(z,f,pool,m):
 if m==1:return strip(C.sig_odd(z,f),pool)
 Q=2*m-1;G=4*m;ans=1
 for d,a in blocks(z,f):
  a=strip(a,pool)
  if a<Q or (z in (7,349667,1229048719) and m%z==0 and z%4==3 and d%2):ans*=a;continue
  if Q<=d:continue
  g=gcd(G,d)
  if (Q-1)%g:ans*=a;continue
  n=d//g;step=G*n;r=(Q+G*(((1-Q)//g)*pow(G//g,-1,n)%n))%step or step
  c=a*pow(r,-1,step)%step or step
  if r*c>a or (r*(c+step)>a and (a%c or (a//c)%step!=r%step)):ans*=a
 return ans

def solve(st,rs,ed,head,lin=1,k=1,weights=None,old=False,m=1):
 # weights are the fractions w/k used on incoming edges of named nonfixed columns
 wt=weights or {}; assert all(0<=v<k for v in wt.values());vs=set(rs)|{a for a,b in ed};assert set(wt)<=vs
 kids={v:[] for v in vs};fixed=prod(st.rows); vpool=prod(vs);pool=vpool*fixed*(st.D if old else 1); caps=[(z,z**(h+1-C.valuation(st.S,z))) for z,h in st.rows.items()];budget=B**k+1;unit=prod(z**C.valuation(st.D,z) for z in rs);external=st.D//unit;assert gcd(external,vpool)==1
 for a,b in ed:kids[b].append(a)
 @cache
 def node(z,h,sp):
  fs=[(2,h+h%2,False)];qok=(z%4==1 and (z+1)%lin==0 and not st.fixed_euler)
  if sp and qok:fs.append((4,h+(1-h)%4,True))
  best=budget;pw=k-wt.get(z,0)
  for step,f,at in fs:
   for _ in range(head):
    n=z**(pw*f)
    if n>=best:break
    y=C.sig_odd(z,f)
    if not any(y%v==0 for v in st.bad) and (old or not any(y%m==0 for _,m in caps)):
     c=reserve(z,f,pool,m);u=n*c**k
     if wt:u*=prod(z0**(w*C.valuation(y,z0)) for z0,w in wt.items() if y%z0==0)
     if u<best:
      ratios=[]
      for a in kids[z]:
       if y%a==0:
        h0=C.valuation(y,a);v=node(a,h0,False);u*=v
        if sp and not at:ratios.append((node(a,h0,True),v))
      if ratios:u=min([u]+[u//den*num for num,den in ratios]);
      best=min(u,best)
    f+=step
   best=min(best,z**(pw*f))
  return best
 if m>1:
  assert all(z%4!=1 or (z+1)%m for z in vs) and not st.fixed_euler
  external=prod(reserve(z,f,fixed*vpool,m) for z,f in st.rows.items())*(2*m-1)
 base=(st.X*external)**k*prod(z**(w*C.valuation(st.D,z)) for z,w in wt.items());args=[(z,C.valuation(st.D,z)) for z in rs];out=[node(z,h,False) for z,h in args];val=base*prod(out)
 return min([val]+[val//v*node(z,h,True) for (z,h),v in zip(args,out) if not st.fixed_euler])

def states(p):
 if p==7:return [(f'{i},{j}',[(7,486),(349667,i),(1229048719,j)],349667**(i-1)) for i,j in json.loads((U/'TwoPivots/Ledger.json').read_bytes())['open']['7']]
 d=json.loads((U/'A/Accepted.json').read_bytes());return [(f'{f}:'+','.join(str(v) for a,v in path),[(19,432),(11842464881317660217,int(f)),*map(tuple,path)],1) for f,pp in d['even'].items() for path in pp]

if __name__=='__main__':
 p,head=map(int,sys.argv[1:3]);vs,edges,cert=donor(p);ss=states(p);print('donor',len(vs),len(edges),flush=True);res=[]
 for name,rows,lin in ss:
  s=C.State(rows);assert not s.conflict;rs,ed=graph(s,vs,edges,lin);a=solve(s,rs,ed,head,lin);f=len(str(a))-1;res.append([f,name,len(rs),len(ed)]);print(name,f,flush=True) if (p==19 or a>B) else None
 (H/f'Scan{p}Head{head}.json').write_text(json.dumps(sorted(res,reverse=True)));print(sorted(res,reverse=True)[:12])
