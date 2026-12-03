"""Exact enhanced multi-target proof; case identities included in the immutable h6 base."""
import sys,json,gzip
from pathlib import Path
from functools import cache
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from ManyH6 import R,O,P,ANCHOR,prepare,state,cost
from BigPrime import PrimeRegistry

def verify():
    assert __debug__;reg0=prepare();data=json.loads(gzip.decompress((P/'H6Grid.json.gz').read_bytes()));pr=PrimeRegistry(data['ecpp']);source=json.loads((P/'H6Receipt.json').read_bytes());assert source['open']==176
    @cache
    def reg(n):return reg0(n) or pr(n)
    seen=set();rows=[];old=O.owner_registry;O.owner_registry=lambda:reg
    try:
        for case in json.loads((H/'AllH6Cases.json').read_bytes()):
            a=int(case['a']);p=int(case['r']);e=int(case['e']);r,es=source['remaining'][str(a)];assert r==p and e in es and (a,p,e) not in seen;seen.add((a,p,e));fixed={19:30,R.T:2,R.SECOND[2]:6,ANCHOR:a,p:e};X,out,D=state(fixed);targets=list(map(int,case['targets']));hints=set(map(int,case['hints']));assert all(t in fixed and t>(R.B//X).bit_length()+1 and fixed[t]>R.C.valuation(out,t) for t in targets) and all(D%s==0 and reg(s) for s in hints);v,w,_=cost(fixed,tuple(targets),hints);assert min(v,w)>R.B;rows.append((a,p,e,len(str(min(v,w).numerator//min(v,w).denominator))-1))
    finally:O.owner_registry=old
    assert rows;return rows
if __name__=='__main__':print(verify())
