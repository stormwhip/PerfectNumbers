"""Branch on true presence of 3,5,11; derive simultaneous absence from abundance. No split on Euler identity omitted."""
import sys,itertools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));from AllHeads import *
from Full48Eight import independently

def run(f,k,S=(3,5,11),rows=None):
 success=True
 pk=rows or (child_domain([(7,34),(T,f)],(19,),Q[f])[0][str(k)] if k else [(7,34),(T,f)])
 state=C.State(pk);K={p for p in set(FACT[f]+ROOT+SMALL) if p not in state.rows and state.D%p==0};t=next(a['tree'] for a in old['records'] if a['f']==52);V={q for q,z in t['owners']}|set(t['roots']); pool=set(S)-K-set(state.rows);assert all(check(q) for q in K|pool)
 def abundant(K):
  a=Fraction(prod(sig(p,e) for p,e in pk),state.X)*prod(Fraction(sig(p,2),p*p) for p in K)
  return a>2 and (state.fixed_euler or all(a*Fraction(p*(p+1),sig(p,2))>2 for p in K if p%4==1))
 for es in itertools.chain.from_iterable(itertools.combinations(sorted(pool),a) for a in range(len(pool)+1)):
  present=set(es);allk=K|present
  if abundant(allk):print('CASE',f,k,es,'abundance',flush=True);continue
  bans=(pool-present)|{p for p in SMALL[:25] if p not in allk|set(state.rows)|{19} and abundant(allk|{p})};s=C.State(pk,present=present,absent=tuple(sorted(bans)));assert not s.conflict
  rt=sorted(allk|{p for p in V if p not in s.rows and not s.D%p});used=set(rt);kids={};ed=[];fr=rt.copy()
  for q,z in t['owners']:kids.setdefault(z,[]).append(q)
  while fr:
   p=fr.pop()
   for q in kids.get(p,[]):
    if q not in used and q not in s.rows and q not in s.bad:used.add(q);ed.append((q,p));fr.append(q)
  hd=96;C.validate_forest(s,rt,ed,hd,check);m=C.Forest(s,rt,ed,hd).lower()[0];n=independently(pk,s.bad,rt,ed,hd,present,{}) if m>B else m;print('CASE',f,k,es,len(str(min(n,m)))-1,'closed',min(n,m)>B,flush=True)
  success=success and min(m,n)>B
 return success
if __name__=='__main__':
 assert __debug__;f,*ks=map(int,sys.argv[1:]);
 for k in ks:run(f,k)
