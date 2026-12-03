"""Exact cross-owner discount competition for the fixed Euler x12/D1 terminal."""
from fractions import Fraction as F
from functools import cache
import json
from math import prod
from pathlib import Path
import runpy
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Scope import HERE, PAIRED, V, packet
sys.path.insert(0,str(PAIRED))
from BanCost import T, admissible_ratio, theorem
R=runpy.run_path(str(HERE/'Replay.py'))
C=T.R.C
assert __debug__ and theorem()
a=json.loads((HERE/'Terminals2x12.json').read_bytes())['branches'][0]
book={}
for fn in ('LateStock.json.gz','Price2x12Chains.json.gz','TerminalOwnerChains.json.gz'):
    book.update(packet(HERE/fn)['ecpp'])
reg,_=R['registries'](book)
B,st=V._seed(a['seed'],reg); ar=V._arithmetic(st)
rows=dict(st.exact); X,out,D=ar.x,ar.sigma,ar.d
assert st.euler and st.ban=={5} and (X,out,D,B)==(a['X'],a['sigma'],a['D'],a['budget'])
cap=B//X; ext=cap//D
chosen=tuple((p,e-C.valuation(out,p)) for p,e in st.exact if p>cap.bit_length()+1 and e>C.valuation(out,p))
targets,gaps=zip(*chosen); degree=2*len(targets); Y=prod(p**j for p,j in chosen)
owners={p:C.valuation(D,p) for p,_ in a['known_owners']}; assert all(d>0 and reg(p) for p,d in owners.items())
# Independently enforce competition for one more finite receiver, without modifying
# the nonramified residue enumeration. Pay no return credit at this receiver.
tracked=targets+(19,); limits=gaps+(30-C.valuation(out,19),); zero=(0,)*len(limits)

def options(p, vals, limit, threshold=False):
    opts={}
    for e in vals:
        q=p**e
        if q>limit:break
        v=admissible_ratio(p,e,targets,gaps,rows,out)
        if v is None or (threshold and v>=1):continue
        z=C.sigma(p,e); vec=tuple(C.valuation(z,t) for t in tracked)
        assert all(w<=t for w,t in zip(vec,limits))
        opts[vec]=min(v,opts.get(vec,v))
    return opts

named={p:options(p,range(c+c%2,cap.bit_length()+1,2),ext*p**c) for p,c in owners.items()}
assert all(named.values())
by={e:T.small_rows(targets,gaps,e,cap) for e in range(2,degree,2)}
large=set().union(*(T.high(p,g,cap,degree,False) for p,g in chosen))
all_bases=large.union(*by.values())-set(rows)-owners.keys()
other={}
for p in all_bases:
    # T.high/T.small_rows are complete for every strictly discounted row.
    es=(e for e in range(2,cap.bit_length()+1,2) if e>=degree or p in by[e])
    opts=options(p,es,cap,True)
    if opts:
        assert zero not in opts
        other[p]={zero:F(1),**opts}

def add(a,b):return tuple(x+y for x,y in zip(a,b))
def combine(a,b):
    z={}
    for va,x in a.items():
        for vb,y in b.items():
            v=add(va,vb)
            if any(i>j for i,j in zip(v,limits)):continue
            q=x*y
            if v not in z or q<z[v]:z[v]=q
    return z

state={zero:F(1)}; standalone=F(1)
for book in (named,other):
    for opts in book.values():
        standalone*=min(opts.values())
        state=combine(state,opts)
assert state
floor=lambda q: len(str(q.numerator//q.denominator))-1
f=X*Y**2*min(state.values())
unnamed=D//prod(p**c for p,c in owners.items())
assert D==unnamed*prod(p**c for p,c in owners.items())
# All unnamed mass is in a single Phi_7 block. The order condition tells
# us the base is 1 mod 14, but does not by itself bound its price above 1.
sig7=T.R.C.sigma(T.R.SECOND[2],6)
assert sig7%unnamed==0 and T.R.SECOND[2]%7!=1
assert all(unnamed%p for p in other)
paid=prod(p**(c+c%2) for p,c in owners.items())
# Ordinary rows alone must complete unnamed debt to a square. This is a
# separate comparison: multiplying it into the price would double charge funds.
from math import isqrt
u=isqrt(unnamed)
if u*u!=unnamed:u+=1
size=X*paid*u*u
# Neither discounted base divides unnamed. For each exact selected return
# vector, the remaining rows pay both (i) net price >=1 and (ii) at least
# the square containing the anonymous debt, minus at most the squared
# remaining return budget. Use max, not product: this is the same money.
def leftover_price(v):
    M=prod(p**(g-i) for p,g,i in zip(targets,gaps,v))
    return max(F(1),F(u*u,M*M))
reserved=X*Y**2*min(q*leftover_price(v) for v,q in state.items())
assert reserved>=f
print(json.dumps(dict(named=len(named),anonymous_discounts=len(other),frontier=len(state),
    named_owner_floor=floor(F(paid)), anonymous_debt_floor=floor(F(unnamed)), independent_size_floor=floor(F(size)),
    independent_floor=floor(X*Y**2*standalone),competition_floor=floor(f),
    competition_gain_floor=floor(min(state.values())/standalone),
    exact_minima_compatible=min(state.values())==standalone, combined_reserve_floor=floor(reserved),
    closed=reserved>B)))
