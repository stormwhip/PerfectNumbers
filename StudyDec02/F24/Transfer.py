"""Transfer minimized-state grafts to other non-overlapping (11,6) prefixes."""
from Axis import *
import argparse, subprocess,gzip
ap=argparse.ArgumentParser();ap.add_argument('f',type=int);ap.add_argument('ks',type=int,nargs='+');a=ap.parse_args();f=a.f
staged=R/'Research/Key11x6/Stage2';old=json.loads((staged/f'F{f}Split0.json').read_bytes());p=old['proof']['pivot'];pr=V.V.load_banks(); bank=set(pr.ecpp)|set(pr.pock)|set(map(int,old['ecpp']))|set(map(int,old['pocklington']));fac=prepare(); hpath=H/f'TransferHints{f}.json';hints.update(json.loads(hpath.read_bytes()) if hpath.exists() else {});start=time.monotonic()
@functools.cache
def factors(n):
 if n==1:return []
 if sp.isprime(n):return [n]
 return [int(t) for t in sp.factorint(n,limit=1200) if sp.isprime(t)]
@functools.cache
def cyclo(z,d):return (z**d-1)//math.prod(cyclo(z,j) for j in sp.divisors(d)[:-1])
for k in a.ks:
 rows=[(11,6),(45319,f),(p,k)];st=C.State(rows);roots=set(old['proof']['aux']['roots'])-{p};ns=[cyclo(p,d) for d in sp.divisors(k+1)[1:]];list(ThreadPoolExecutor(6).map(external,ns));
 for n in ns:
  for x in [n,*hints.get(str(n),[])]:roots.update(factors(x))
 roots=sorted(q for q in roots if q not in st.rows and q not in st.bad and not st.D%q);o={};best=0;hist=[]
 for i in range(140):
  ff=C.Forest(st,roots,list(o.items()),48,record=True);v,m=ff.lower();w=list(ff.witness(m));fl=len(str(v))-1
  print(f,k,i,len(o),fl,flush=True);hist.append([i,len(o),fl,m]);
  if v>best:
   best=v;c=dict(method='forest',head=48,roots=roots,owners=list(o.items()),floor=fl);(H/f'Transfer{f}_{k}.json').write_text(json.dumps(dict(rows=rows,cert=c,history=hist))+'\n')
  if v>V.B:break
  nums={int(n) for q,e,n in w if n>1};list(ThreadPoolExecutor(14).map(external,[n for n in nums if len(str(n))<500 and not sp.isprime(n) and str(n) not in hints]));hpath.write_text(json.dumps(hints)+'\n');add=sorted({(t,q) for q,e,n in w for x in [int(n),*hints.get(str(n),[])] for t in factors(x) if t not in roots and t not in o and t not in st.rows and t not in st.bad and st.D%t},reverse=True)
  if not add:break
  for q,z in add:o.setdefault(q,z)
