"""Whole-fiber witness-directed forest search; FactorDB labels are hints only."""
from scan import H,R,V,Q,BASE,dump,cyclo
import argparse,sys,time,math,json
from functools import cache
from concurrent.futures import ThreadPoolExecutor
import requests,sympy as sp,gmpy2
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('f',type=int,choices=(1,2,8,30));p.add_argument('--dir',type=Path,required=True);p.add_argument('--rounds',type=int,default=35);p.add_argument('--hints',type=Path);p.add_argument('--head',type=int,default=24);p.add_argument('--k',type=int);p.add_argument('--seed',type=Path);p.add_argument('--deep',type=int);p.add_argument('--extra',type=int);p.add_argument('--ordinary',action='store_true');p.add_argument('--blocks',action='store_true');p.add_argument('--five',choices=['absent','exception']);p.add_argument('--ban3',action='store_true');p.add_argument('--online',action='store_true');a=p.parse_args();a.dir.mkdir(exist_ok=True,parents=True);V.bind(R);C=V.C
# GMP is discovery-only; no acceleration patches in the offline verifier.
def strip(n,u):
    while (g:=gmpy2.gcd(n,u))>1:n//=g
    return int(n)
C.nonsupport=strip; C.gcd=gmpy2.gcd
BASE[8]=BASE[2]+[109,2382581701,332115733,210132620497,68433907813744673971,14064240588598838205034040878172873023677817327351810593524083];BASE[30]=[3349427]
rows=[(11,18),(Q,a.f)];pivot={1:278218153,2:24971188701246393499693,8:24971188701246393499693,30:3349427}[a.f]
if a.k:rows.append((pivot,a.k))
if a.extra:assert a.f==30 and a.k==22;rows.append((461,a.extra))
if a.deep:
    deepprime={2:571,6:9619414659135667,126:5060037887}[a.extra];rows.append((deepprime,a.deep))
assert not a.ban3 or (a.f==1 and math.prod(V.sigma(z,2) for z in [3,5,31,11])>2*math.prod(z**2 for z in [3,5,31,11]));assert not a.five or (a.f==2 and not a.k);banned=(3,) if a.ban3 else ((5,) if a.five=='absent' else ());
if a.five=='exception':
    from bans import abundance_bans
    rows.extend([(3,4),(5,1)]);banned=abundance_bans(rows,BASE[2][1:],sp.isprime)
st=C.State(rows,absent=banned);roots=sorted(p for p in BASE[a.f] if st.D%p==0);
if a.five=='exception':roots=sorted(set(roots+[11])-{p for p,k in rows});assert not st.conflict
o={}; history=[];best=0
hints={} if not a.hints else json.loads(a.hints.read_text());hp=a.dir/f'hints{a.f}.json'; hints.update(json.loads(hp.read_text()) if hp.exists() else {})
@cache
def factor(n):
    if sp.isprime(n):return [n]
    hs=hints.get(str(n));
    if hs is None and a.online and len(str(n))<650:
        try:
            resp=requests.get('https://factordb.com/api',params={'query':str(n)},timeout=5);resp.raise_for_status();hs=[int(x) for x,e in resp.json()['factors']];hints[str(n)]=hs
        except (KeyError,ValueError,requests.RequestException):pass
    fs=set(hs or ());
    if not fs or not any(sp.isprime(z) for z in fs):fs.update(sp.factorint(n,limit=1000))
    return [int(x) for x in fs if x>2 and n%x==0 and sp.isprime(x)]
if a.k:
    roots=sorted(p for p in set(roots+factor(V.sigma(pivot,a.k))) if st.D%p==0 and p not in st.rows and p not in st.bad)
if a.extra:
    roots=sorted(set(roots)|{p for d in sp.divisors(a.extra+1)[1:] for p in factor(cyclo(461,d)) if st.D%p==0 and p not in st.rows and p not in st.bad})
if a.deep:
    roots=sorted(set(roots)|{p for d in sp.divisors(a.deep+1)[1:] for p in factor(cyclo(deepprime,d)) if st.D%p==0 and p not in st.rows and p not in st.bad})
if a.seed:
    seed=json.loads(a.seed.read_bytes());roots=sorted(set(roots)|{p for p in seed['cert']['roots'] if st.D%p==0 and p not in st.rows and p not in st.bad}); candidates={int(u):int(v) for u,v in seed['cert']['owners']};roots=sorted(set(roots)|{p for p in candidates if st.D%p==0}); reach=set(roots)
    for _ in range(len(candidates)+1):
        new={u:v for u,v in candidates.items() if v in reach and u not in reach|set(st.rows)|set(st.bad) and st.D%u};o.update(new);reach.update(new)
        if not new:break
C.validate_forest(st,roots,list(o.items()),a.head,sp.isprime)
if a.ordinary:st.fixed_euler=True  # discovery objective: exterior Euler; never pass as a full forest
t=time.process_time();w=time.monotonic()
with ThreadPoolExecutor(4) as pool:
    for i in range(a.rounds):
        ff=C.Forest(st,roots,list(o.items()),a.head,record=True);v,m=ff.lower();fl=V.floor10(v);hist=[i,fl,len(o),m];history.append(hist);print(hist,flush=True)
        if v>best:
            best=v;dump(a.dir/f'best{a.f}.json',dict(rows=rows,absent=banned,ordinary_only=a.ordinary,cert=dict(method='forest',roots=roots,owners=list(o.items()),head=a.head,floor=fl),history=history,cpu=time.process_time()-t,wall=time.monotonic()-w))
        if v>V.B:break
        ws=list(ff.witness(m));sources={}
        for q,e,n in ws:
            if n<=1:continue
            parts={int(n)}
            if a.blocks:
                parts.update(int(gmpy2.gcd(n,cyclo(q,d))) for d in sp.divisors(e+1)[1:]);parts.discard(1)
            for part in parts:sources.setdefault(part,set()).add(q)
        ns=sorted(sources);fm=dict(zip(ns,pool.map(factor,ns)));add=sorted({(p,q) for n in ns for q in sources[n] for p in fm[n] if p not in set(st.rows)|set(st.bad)|set(roots)|set(o) and st.D%p},reverse=True)
        if not add:break
        for z,q in add:o.setdefault(z,q)
        if a.online:dump(hp,hints)
