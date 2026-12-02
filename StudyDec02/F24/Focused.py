"""Use online divisor hints only on minimizing cofactors; no hints enter replay."""
from Axis import *
import argparse
p=argparse.ArgumentParser();p.add_argument('mode',choices=('any','no3','has3'));p.add_argument('--k',type=int,default=0);a=p.parse_args();pr=[3] if a.mode=='has3' else [];ab={'any':[],'has3':[5],'no3':[3]}[a.mode];rows=list(ROWS); z=ROOT[-1]
fac=prepare();roots=sorted(set(ROOT)|set(pr));
if a.k:
 rows.append((z,a.k));base=json.loads((H/'Axis2_36.json').read_bytes())['records'][str(a.k)]['certificate'];roots=sorted(set(base['roots'])|set(pr))
st=C.State(rows,present=pr,absent=ab); ban=set(st.rows)|set(st.bad)|set(roots);o={}; best=0;hist=[]; out=H/f'Focus_{a.mode}_{a.k}.json'
for i in range(180):
 ff=C.Forest(st,roots,list(o.items()),48,record=True);v,m=ff.lower();w=list(ff.witness(m));fl=len(str(v))-1
 nums={int(n) for q,e,n in w if n>1};list(ThreadPoolExecutor(12).map(external,[n for n in nums if n not in S.prime_bank and len(str(n))<500 and not sp.isprime(n) and str(n) not in hints]))
 add=sorted({(f,q,e) for q,e,n in w for x in [int(n),*hints.get(str(n),[])] for f in fac(x) if f not in ban and f not in o and st.D%f},reverse=True)
 hist.append([i,fl,m,add[:2]]);
 if v>best:
  best=v; cert=dict(method='forest',head=48,roots=roots,owners=list(o.items()),floor=fl);out.write_text(json.dumps(dict(rows=rows,pr=pr,ab=ab,cert=cert,pock=S.pock,history=hist))+'\n')
 print(i,len(o),fl,flush=True)
 if v>V.B or not add:break
 for t,q,e in add:o.setdefault(t,q)
