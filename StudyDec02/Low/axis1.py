"""Discovery for v_Q=1, on the complete 278218153 axis. Restore the whole forest on each exact state."""
import sys,json,gzip,time,argparse
from pathlib import Path
from scan import R,V,BASE,Q,cyclo,dump,sp
from functools import cache
import gmpy2 as g
from math import prod
ap=argparse.ArgumentParser();ap.add_argument('--work',type=Path,required=True);ap.add_argument('--seed',type=Path,required=True);ap.add_argument('--hints',nargs='+',type=Path,required=True);a=ap.parse_args();a.work.mkdir(exist_ok=True);V.bind(R);C=V.C
p=278218153;rows=[(11,18),(Q,1)];st0=C.State(rows,absent=[3]);seed=json.loads(a.seed.read_bytes());owners=dict(seed['cert']['owners']);roots=set(BASE[1]);candidates=set(owners)|roots;hints={}
for h in a.hints:hints.update(json.loads(h.read_bytes()))
@cache
def fs(n):
    if n<=1:return ()
    cand=set(hints.get(str(n),[]));cand.add(n)
    if all(not sp.isprime(z) for z in cand):cand.update(map(int,sp.factorint(n,limit=500)))
    return tuple(sorted(z for z in cand if z>2 and n%z==0 and sp.isprime(z)))
def strip(x,u):
    while (d:=g.gcd(x,u))>1:x//=d
    return int(x)
C.gcd=g.gcd;C.nonsupport=strip
records={};t=time.process_time()
for k in V.children(rows,p)[0]:
    rs=rows+[(p,k)];s=C.State(rs,absent=[3]);r=sorted({z for z in candidates|set(z for d in sp.divisors(k+1)[1:] for z in fs(cyclo(p,d))) if s.D%z==0 and z not in s.rows and z not in s.bad});o={};reach=set(r)
    if s.conflict:records[str(k)]={'method':'conflict'};continue
    while True:
        add={u:v for u,v in owners.items() if v in reach and u not in reach|set(s.rows)|set(s.bad) and s.D%u};o.update(add);reach.update(add)
        if not add:break
    best=0;path=a.work/f'cell{k}.json';previous=json.loads(path.read_bytes()) if path.exists() else None
    if previous and previous['cert']['floor']>=2400:records[str(k)]=previous['cert'];continue
    if previous:
        saved=previous['cert'];o=dict(saved['owners']);r=saved['roots']
    for j in range(9):
        ff=C.Forest(s,r,list(o.items()),90,record=True);v,m=ff.lower();fl=V.floor10(v)
        if v>best:
            best=v;c=dict(method='forest',roots=r,owners=list(o.items()),head=90,floor=fl);dump(path,dict(rows=rs,absent=[3],cert=c,history=[[j,fl,len(o),m]]));records[str(k)]=c
        if v>V.B:break
        adds=sorted({(z,q) for q,e,n in ff.witness(m) if n>1 for z in fs(int(n)) if z not in set(s.rows)|set(s.bad)|set(r)|set(o) and s.D%z},reverse=True)
        if not adds:break
        for z,q in adds:o.setdefault(z,q)
    print(k,V.floor10(best),len(r),flush=True)
dump(a.work/'summary.json',dict(cpu=time.process_time()-t,floors={k:c.get('floor') for k,c in records.items()}))
