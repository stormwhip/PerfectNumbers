"""Probe complete remaining firsts by directed witness grafts and inline ECPP generation."""
from Axis import *
import argparse,subprocess
p=argparse.ArgumentParser();p.add_argument('firsts',nargs='+',type=int);p.add_argument('--gp',required=True);p.add_argument('--rounds',type=int,default=100);a=p.parse_args();
@functools.cache
def factors(n):
 if n==1:return []
 if sp.isprime(n):return [n]
 return [int(t) for t in sp.factorint(n,limit=500) if sp.isprime(t)]
@functools.cache
def cyclo(z,d):return (z**d-1)//math.prod(cyclo(z,j) for j in sp.divisors(d)[:-1])
pr=V.V.load_banks();bank=set(pr.ecpp)|set(pr.pock); gpbook={};
for f in a.firsts:
 rows=[(11,6),(45319,f)];st=C.State(rows);roots={43};ns=[cyclo(45319,d) for d in sp.divisors(f+1)[1:]];list(ThreadPoolExecutor(6).map(external,ns));
 for n in ns:
  for x in [n,*hints.get(str(n),[])]:roots.update(factors(x))
 roots=sorted(q for q in roots if q not in st.rows and q not in st.bad and st.D%q==0);o={};best=0;hist=[]
 for i in range(a.rounds+1):
  ff=C.Forest(st,roots,list(o.items()),48,record=True);v,m=ff.lower();w=list(ff.witness(m));fl=len(str(v))-1;hist.append([i,len(o),fl,m]);print(f,i,len(o),fl,flush=True)
  if v>best:best=v;c=dict(method='forest',head=48,roots=roots,owners=list(o.items()),floor=fl)
  if v>V.B:break
  nums={int(n) for q,e,n in w if n>1};list(ThreadPoolExecutor(14).map(external,[n for n in nums if len(str(n))<500 and not sp.isprime(n) and str(n) not in hints]));add=sorted({(t,q) for q,e,n in w for x in [int(n),*hints.get(str(n),[])] for t in factors(x) if t not in roots and t not in o and t not in st.rows and t not in st.bad and st.D%t},reverse=True)
  if not add:break
  for q,z in add:o.setdefault(q,z)
 if best>V.B:
  used={q for q in roots+[z for z,q in c['owners']] if q>=2**64 and q not in bank}; print('certifying',f,len(used),flush=True)
  for q in sorted(used-set(gpbook)):
   r=subprocess.run([a.gp,'-fq'],input=f'default(parisizemax,1000000000)\nprint(primecert({q}))\n',capture_output=True,text=True,check=True);gpbook[q]=json.loads(r.stdout.strip());assert gpbook[q]
  (H/f'First{f}.json').write_text(json.dumps(dict(rows=rows,proof=c,ecpp={q:gpbook[q] for q in used},history=hist))+'\n')
 else:(H/f'First{f}Scout.json').write_text(json.dumps(dict(rows=rows,certificate=c,history=hist))+'\n')
