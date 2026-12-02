"""Cold verifier/discovery for explicit frozen Residual4 cells, separate from the 22 nulls."""
from pathlib import Path
import argparse,sys
from datetime import datetime,timezone,timedelta
from hashlib import sha256
from functools import cache
sys.path.insert(0,str(Path(__file__).resolve().parent))
from DomainCore import RES,State,Fact,B,Q,sig,floor10,must,prime64,sieve
from VerifyBatch import donor_sets,scoped,load,save,CANDIDATES
from ForestCore import make_checker,score,validate,transplant,ban_extras
from SupportSplit import branches,PresentState,replay_record
from ShortSplit import sources


def frozen():
    must(sha256(RES.read_bytes().replace(b'\r\n',b'\n')).hexdigest()=='e6d4d5403d4ccaf2af95ac2c72e3de5e168b49663e83a1551310fb5f1dadafd1','wrong frozen Residual4')
    return {t:r for t,r in load(RES)['remaining'].items() if r is not None}


def rows(t,p,h,ck):
    a,j,v=map(int,t.split(','));must(a in (12,42) and j in (2,6,10) and v>=2 and v%2==0,'old exact scope')
    T=sig(Q,12)//13
    q=[(7,12),(Q,a),(173 if a==42 else T,j),(3 if a==42 else 3453283,v)]
    must(all(ck(k) for k,_ in q) and sig(7,12)==Q,'prefix proof')
    if a==42: must(sig(Q,a)%173==0,'173 compulsion')
    else: must(j==2 and sig(Q,12)==13*T and sig(T,2)%3==0 and sig(T,2)%3453283==0,'resolved f12 scope')
    must(sig(7,12)*sig(3,2)*6>2*7**12*3**2*5,'5 exclusion')
    must(ck(p) and p not in dict(q) and State(q).D%p==0,'compulsory old pivot')
    return q+[(p,h)]


def replay(path):
    f=frozen(); d=load(path); ck=make_checker(d['pivot_ecpp']); seen=set(); pc=set(); cache0={}
    for r in d['records']:
        t,h=r['tag'],r['h']; key=(t,h); p=f[t]['pivot']
        must(h in f[t]['exponents'] and key not in seen,'non-frozen or duplicate cell')
        rr=rows(t,p,h,ck)
        pc.update(str(q) for q,_ in rr if q>=2**64)
        must(replay_record(r,rr,cache0),'incomplete optional-support cell',t,h)
        seen.add(key)
    must(seen and pc==set(d['pivot_ecpp']),'empty or unused pivot witness')
    groups={t for t,_ in seen if all((t,k) in seen for k in f[t]['exponents'])}
    print('PASS frozen explicit cells',sorted(seen),'whole explicit parents',sorted(groups),flush=True)
    return seen,groups
