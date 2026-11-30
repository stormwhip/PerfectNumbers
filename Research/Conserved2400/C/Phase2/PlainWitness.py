from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Indiv import *

def witness(n,mode,head=24):
 rr,T=state_rows()[n];st=C.State(rr);vs,es,ck=graphmode(mode);roots,e=graph(st,vs,es,T);kids=defaultdict(list);named=set(roots)|{a for a,b in e};pool=prod(named)*prod(st.rows);c=486-V(st.S,p);d=st.rows[t]-V(st.S,t)
 for a,b in e:kids[b].append(a)
 @cache
 def nd(z,h):
  f=h+h%2;best=B+1;choice=None
  for _ in range(head):
   if z**f>=best:break
   y=sig(z,f);a,b,ok=vm(z,f)
   if ok and a<=c and b<=d:
    ch=[(x,V(y,x)) for x in kids[z] if y%x==0];v=z**f*strip_block(y,pool)*prod(nd(x,g)[0] for x,g in ch)
    if v<best:best=v;choice=(f,y,ch)
   f+=2
  if z**f<best:best=z**f;choice=(f,1,[])
  return best,choice
 entries={}
 def rec(z,h):
  w,(f,y,ch)=nd(z,h);entries[z]=[f,[a for a,k in ch]]
  for a,k in ch:rec(a,k)
 for z in roots:rec(z,V(st.D,z))
 spent=set(entries);incoming=st.S*prod(sig(z,v[0]) for z,v in entries.items());lost=sorted([(z,V(incoming,z)) for z in named if incoming%z==0 and z not in spent],key=lambda kv:-kv[0].bit_length()*kv[1]);loop=[(z,V(incoming,z),entries[z][0]) for z in spent if V(incoming,z)>entries[z][0]]
 return entries,lost,loop
if __name__=='__main__':
 a,b,c=witness(sys.argv[1],sys.argv[2]);print('chosen',len(a),a);print('lost',len(b),b[:50]);print('oversub',c)
