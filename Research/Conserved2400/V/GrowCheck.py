"""V independent true activation and optional-Euler replay for E's Growth receipts."""
from pathlib import Path
import json,sys
from functools import cache
from fractions import Fraction as F
from math import prod
from ForestCheck import pack,Recheck,lower,xs,roots0
from SevenDomain import T,Q,R,PIV,form,B,domain
from FifthCheck import sig,prime
E=Path(__file__).resolve().parent.parent/'E';old=next(r['tree'] for r in pack['records'] if r['f']==52)
small=[p for p in range(3,100000,2) if prime(p)];new={z for f in json.loads((E/'NextBank.json').read_bytes()).values() for z in f if z!=2}
ck=cache(Recheck(pack['ecpp']|json.loads((E/'NextChains.json').read_bytes()),pack['pocklington']).prime);assert all(ck(z) for z in new);fact={4:[5,19235220987001,Q],6:[7,43,31333,19131421,405179025475635209,PIV[6]]};extra=set(small+xs+roots0)|new

def run(f,k,third=None):
    rows=[(7,34),(T,f),(PIV[f],k)];suf=''
    if third:
        z,h=third;assert ck(z) and h in domain(rows,z)[0];rows.append((z,h));suf=f'-{z}-{h}'
    x,d=form(rows);known={p for p in extra|set(fact[f]) if d%p==0};ab=F(prod(sig(p,h) for p,h in rows),x);fix=set(dict(rows));sp=any(h%2 for p,h in rows)
    def over(ps):
        w=ab*prod(F(sig(p,2),p*p) for p in ps);return min([w]+([] if sp else [w*p*(p+1)/sig(p,2) for p in ps if p%4==1]))>2
    bad={19}|{p for p in small[:25] if p not in known|fix and over(known|{p})};vs=set(old['roots'])|{q for q,z in old['owners']};roots={p for p in vs if p not in fix|bad and d%p==0};todo=list(roots);seen=set(roots);out=[];children={}
    for q,z in old['owners']:children.setdefault(z,[]).append(q)
    while todo:
        z=todo.pop()
        for p in children.get(z,[]):
            if p not in seen|fix|bad:out.append((p,z));seen.add(p);todo.append(p)
    roots|=known;out=[(p,z) for p,z in out if p not in roots];rec=json.loads((E/f'Growth-{f}-{k}{suf}.json').read_bytes());ec=cache(Recheck(rec['ecpp'],{}).prime);newedges=list(map(tuple,rec['extra']));newchildren={q for q,z in newedges}
    data=dict(roots=roots,owners=out+newedges,head=rec['head']);v=lower(rows,[],data,bad=bad,checker=lambda p:ec(p) if p in newchildren else ck(p));assert v>B;print('growth',f,k,third,len(str(v))-1,flush=True)
if __name__=='__main__':
    assert __debug__;f=int(sys.argv[1]);
    for k in map(int,sys.argv[2:]):run(f,k)
