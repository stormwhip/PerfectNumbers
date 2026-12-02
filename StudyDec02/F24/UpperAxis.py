"""Bounded scout on largest certified/divisibility-checked carried pivot, no grants to misses."""
from Axis import *
import argparse,subprocess
p=argparse.ArgumentParser();p.add_argument('firsts',nargs='+',type=int);p.add_argument('--gp',required=True);p.add_argument('--rounds',type=int,default=30);a=p.parse_args();pr=V.V.load_banks();bank=set(pr.ecpp)|set(pr.pock)
@functools.cache
def cyclo(z,d):return (z**d-1)//math.prod(cyclo(z,j) for j in sp.divisors(d)[:-1])
@functools.cache
def factors(n):
 if n==1:return []
 if sp.isprime(n):return [n]
 return [int(t) for t in sp.factorint(n,limit=500) if sp.isprime(t)]
def divisors(z,k):
 ns=[cyclo(z,d) for d in sp.divisors(k+1)[1:]];list(ThreadPoolExecutor(6).map(external,[n for n in ns if len(str(n))<=2400]));return sorted({t for n in ns for x in [n,*hints.get(str(n),[])] for t in factors(x)})
for f in a.firsts:
 rows=[(11,6),(45319,f)];st=C.State(rows);roots=sorted({43,*divisors(45319,f)}-set(st.rows)-set(st.bad));p=max(roots);dom,tail=V.independent_dom(rows,p,(),());print('axis',f,p,len(dom),flush=True);cases={};book={};logs={}
 if len(dom)>80 or p==43:continue
 for k in reversed(dom):
  rs=rows+[(p,k)];st=C.State(rs);rr=sorted((set(roots)-{p}|set(divisors(p,k)))-set(st.rows)-set(st.bad));o={};hist=[]
  for i in range(a.rounds+1):
   ff=C.Forest(st,rr,list(o.items()),48,record=True);v,m=ff.lower();fl=len(str(v))-1;hist.append(fl)
   if v>V.B:cases[str(k)]=dict(method='forest',roots=rr,owners=list(o.items()),head=48,floor=fl);break
   if fl<1150 or i==a.rounds:break
   w=list(ff.witness(m));nums={int(n) for q,e,n in w if n>1};list(ThreadPoolExecutor(10).map(external,[n for n in nums if len(str(n))<=500 and not sp.isprime(n) and str(n) not in hints]));add=sorted({(t,q) for q,e,n in w for x in [int(n),*hints.get(str(n),[])] for t in factors(x) if t not in rr and t not in o and t not in st.rows and t not in st.bad and st.D%t},reverse=True)
   if not add:break
   for t,q in add:o.setdefault(t,q)
  logs[k]=hist;print(f,k,fl,flush=True)
  if str(k) in cases:
   c=cases[str(k)]
   for q in sorted({p,*rr,*(q for q,z in c['owners'])}-bank):
    if q<2**64 or q in book:continue
    rep=subprocess.run([a.gp,'-fq'],input=f'default(parisizemax,1000000000)\nprint(primecert({q}))\n',capture_output=True,text=True,check=True);book[q]=json.loads(rep.stdout.strip());assert book[q]
  (H/f'Upper{f}.json').write_text(json.dumps(dict(f=f,pivot=p,domain=dom,tail=tail,cases=cases,ecpp=book,logs=logs))+'\n')
