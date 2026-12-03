"""Complete original second cells under f=12. Explicit certificate on every live exact split child."""
from pathlib import Path
from functools import cache
from math import prod
import json,sys
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));import ManyTargets as V;import ExactState as E;from BigPrime import prime64,PrimeRegistry

def run(path):
    assert __debug__;f,h=map(int,path.stem[1:].split('_'));r=E.R;assert f==12 and h in json.loads((r.HERE/'Receipt.jsonl').read_text().splitlines()[-1])['open_seconds'][str(f)];rows={19:30,r.T:f,r.SECOND[f]:h};tab={};counts={'split':0,'odd':0,'cost':0};floors=[]
    for p in (r.HERE/'Registry.json',H/'OwnerPrimes.json',*sorted(H.glob('SplitPrimes*.json'))):tab.update(json.loads(p.read_bytes())['ecpp'])
    @cache
    def prime(n):return prime64(n) if n<2**64 else str(n) in tab and PrimeRegistry({str(n):tab[str(n)]})(n)
    def visit(row,tree):
        assert isinstance(tree,list) and tree and tree[0] in counts;kind=tree[0];counts[kind]+=1;X,out,D=E.state(row)
        if kind=='odd':
            _,ss=tree;assert len(ss)==len(set(ss)) and all(prime(s) and r.C.valuation(D,s)%2 for s in ss);eu=1 if any(e%2 for e in row.values()) else max([1,*[s for s in ss if s%4==1]]);assert X*D*prod(ss)>r.B*eu
        elif kind=='cost':
            _,ts,hs=tree;assert len(set(ts))==len(ts) and all(t in row and row[t]>r.C.valuation(out,t) for t in ts);assert all(prime(t) and D%t==0 for t in hs);v=V.cost(row,tuple(ts),hs);assert v and min(v[:2])>r.B;z=min(v[:2]);floors.append(len(str(z.numerator//z.denominator))-1)
        else:
            _,s,children=tree;assert s not in row and prime(s) and D%s==0;es=E.split(row,s);assert {str(e) for e in es}==children.keys()
            for e in es:visit({**row,s:e},children[str(e)])
    save=E.O.owner_registry;E.O.owner_registry=lambda:prime
    try:visit(rows,json.loads(path.read_bytes()))
    finally:E.O.owner_registry=save
    return {'cell':[f,h],'nodes':counts,'least_price':min(floors) if floors else None}
if __name__=='__main__':
    files=sorted((H/'JointSplits').glob('F*.json'));assert files
    for p in files:print(json.dumps(run(p)),flush=True)
