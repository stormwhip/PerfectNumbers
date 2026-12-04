"""Standalone frozen-packet verifier. No Compose, Engine, Trees or factor bank."""
import argparse,gzip,json,sys
from functools import cache
from hashlib import sha256
from math import gcd,prod
from pathlib import Path
H=Path(__file__).resolve().parent;R=H.parents[1];sys.path.insert(0,str(H.parent/'Low'));import Check as L
B=L.B;P=L.P;A,Y=sorted((int(q) for q,e in L.D0['6']['factors']),reverse=True)[:2]
book=json.loads((H/'Hints.json').read_bytes())['pock'];extra=json.loads((H/'ExtraECPP.json').read_bytes()); prefix=json.loads((H.parent/'Low/Prefix.json').read_bytes())['6']
@cache
def prime(q):
 if q<2**64:return L.PrimeCheck.prime64(q)
 if str(q) in book:
  fs=book[str(q)];z=1;seen=set()
  for p,e,a in fs:
   assert p not in seen and 2<=p<q and e>0 and prime(p);seen.add(p);z*=p**e
   assert (q-1)%p==0 and pow(a,q-1,q)==1 and gcd(pow(a,(q-1)//p,q)-1,q)==1
  return (q-1)%z==0 and z*z>q
 if str(q) in L.ec:return L.certified(q)
 if str(q) in extra:chain=extra[str(q)]
 else:chain=json.loads(gzip.decompress((R/'NightOrder/ECPP'/(sha256(str(q).encode()).hexdigest()[:24]+'.json.gz')).read_bytes()))
 n=q
 for row in chain:assert n==row[0];n=L.PrimeCheck.level(*row)
 return L.PrimeCheck.prime64(n)

def walk(b,ex,t,stats):
 if t is None:stats['opens']+=1;return False
 r=object.__new__(L.Replay);r.rows=dict(ex);assert len(ex)==len(r.rows)
 r.odd=sum(e%2 for p,e in ex);r.ban={'3':19*5,'5':19*3,'neither':19*3*5}[b];pres={int(b)} if b!='neither' and int(b) not in r.rows else set();r.X=prod(p**e for p,e in ex);sig=prod(L.raw(p,e) for p,e in ex);r.S=sig//2**r.odd;d=L.strip(r.S,prod(r.rows));conflict=(r.odd>1 or any(e%2 and (p%4!=1 or e%4!=1) for p,e in ex) or gcd(prod(pres)*r.X*r.S,r.ban)>1 or any(r.S%p**(e+1)==0 for p,e in ex) or sig>=2*r.X or r.X*d>B)
 if t=='conflict':assert conflict;stats['conflict']+=1;return True
 assert not conflict and type(t)==list and len(t) in (2,4)
 roots,edges=t[:2];r.roots=set(roots);owners=dict(edges);V=r.roots|set(owners);assert len(roots)==len(r.roots) and len(owners)==len(edges) and not r.roots&set(owners)
 assert all(prime(p) and p not in r.rows and r.ban%p for p in V);assert all(d%p==0 or p in pres for p in roots);assert all(d%p and p not in pres and z in V for p,z in edges)
 r.kids={p:[] for p in V}
 for p,z in edges:r.kids[z].append(p)
 seen=set();todo=list(roots)
 while todo:
  q=todo.pop();assert q not in seen;seen.add(q);todo.extend(r.kids[q])
 assert seen==V
 r.lo={p:max(1,L.val(d,p)) for p in roots};r.head=64;r.base=r.X*d//prod(p**L.val(d,p) for p in roots);r.pool=r.X*d*prod(owners)*prod(pres);r.cell=cache(r._cell)
 if len(t)==2:
  assert r.other([])[1]>B,(b,ex);stats['forest']+=1;r.cell.cache_clear();return True
 q,kids=t[2:];assert q in roots;tail=r.other([q]);legal=[]
 # Consider every exponent large enough to absorb the forced valuation;
 # beyond this exact bare-power bound even the most favourable rest is too large.
 for e in range(r.lo[q],5032):
  if q**e*tail[1]>B:break
  if e%2 and (e%4!=1 or q%4!=1 or r.odd):continue
  if L.merge(tail,r.entry(q,e,True))[1]<=B:legal.append(e)
 else:raise AssertionError('tail not exhausted')
 have=[e for e,c in kids];assert have==legal,(b,ex,q,have,legal);r.cell.cache_clear();stats['split']+=1;children=[walk(b,ex+[(q,e)],c,stats) for e,c in kids];return all(children)

def main():
 assert __debug__
 cli=argparse.ArgumentParser();cli.add_argument('--prefix',action='store_true',help='also independently check original rectangular coverage');args=cli.parse_args()
 if args.prefix:L.main()
 rec=json.loads(gzip.decompress((H/'Packet.json.gz').read_bytes()));assert set(rec)==set(prefix)=={'3','5','neither'}
 summary={};stats=dict(conflict=0,forest=0,split=0,opens=0)
 for b,ps in rec.items():
  assert [p[:2] for p in ps]==prefix[b];unclosed=[]
  for a,y,t in ps:
   if not walk(b,[(7,18),(P,6),(A,a),(Y,y)],t,stats):unclosed.append([a,y])
  summary[b]=unclosed;print(b,'open',unclosed,flush=True)
 assert stats['opens']==0 and not any(summary.values()), 'incomplete h=6 packet'
 print('stats',stats,'closed',sum(map(len,prefix.values()))-sum(map(len,summary.values())),'/ 118');return summary
if __name__=='__main__':main()
