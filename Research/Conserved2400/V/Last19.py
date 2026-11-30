"""Separate rerooting and support-cube checker for the last 19 cells of f24, from E's documented prior scope."""
import json,sys
from pathlib import Path
from fractions import Fraction as F
from itertools import product
from math import prod
from functools import cache
from ForestCheck import pack,Recheck,lower,xs,roots0
from SevenDomain import T,Q,R,form,domain,B
from FifthCheck import sig,prime
E=Path(__file__).resolve().parent.parent/'E';ext=set(z for fs in json.loads((E/'Factors.json').read_bytes()).values() for z in fs if z!=2);checker=cache(Recheck({**pack['ecpp'],**json.loads((E/'Chains.json').read_bytes())},pack['pocklington']).prime);assert all(checker(z) for z in ext)
small=[p for p in range(3,100000,2) if prime(p)];extra=sorted(set(small+xs+roots0+[5,101,19235220987001,Q])|ext);don=next(r['tree'] for r in pack['records'] if r['f']==52)

def run(rows,split=False):
    x,d=form(rows);ks={p for p in extra if d%p==0};ab0=F(prod(sig(p,h) for p,h in rows),x);hasEuler=any(h%2 for p,h in rows)
    def over(ps):
        plain=ab0*prod(F(sig(p,2),p*p) for p in ps);return min([plain]+([] if hasEuler else [plain*p*(p+1)/sig(p,2) for p in ps if p%4==1]))>2
    optional=sorted({3,5,11,13}-set(dict(rows))-ks) if split else [];res=[]
    for mask in product((False,True),repeat=len(optional)):
        present={p for p,v in zip(optional,mask) if v};k=ks|present
        if over(k):res.append('abundance');continue
        bad={19}|(set(optional)-present)|{p for p in small[:25] if p not in k|set(dict(rows)) and over(k|{p})};v=lower(rows,extra,don,96,bad,{p:1 for p in present},checker);assert v>B,(rows,mask,len(str(v))-1);res.append(len(str(v))-1)
    print(rows[-1],res,flush=True)

def main():
    first=[(7,34),(T,24)];ds,tail=domain(first,Q);assert len(ds)==20 and tail==63
    if '--all' in sys.argv:
        for e in sorted(ds-{1}):run(first+[(Q,e)])
        children,tailR=domain(first+[(Q,1)],R);assert len(children)==48 and tailR==195
        for k in sorted(children):run(first+[(Q,1),(R,k)],split=True)
    else:
        for e in (4,6):run(first+[(Q,e)])
        for k in (4,12,16,18,22,28,30):run(first+[(Q,1),(R,k)],split=k in (4,18,22))
if __name__=='__main__':
    assert __debug__;sys.set_int_max_str_digits(0);main()
