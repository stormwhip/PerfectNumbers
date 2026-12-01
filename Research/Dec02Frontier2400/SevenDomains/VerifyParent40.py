"""Exact first-exponent reconciliation for parent 42,2,40."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from DomainCore import HERE,make,must
from VerifyBatch import load,replay as forest
from VerifyCompact import verify as compact
from ShortSplit import replay as nested
from SupportSplit import replay_support

TAG='42,2,40'
BASE=['Compact45','ForestWave4','ForestWave5','ForestWave6']

def main():
    d=load(HERE/'Domains.json'); must(make(d['sieve_exclusive'],d['extra_primes'])==d,'exact domain mismatch')
    ds=d['records']; r=ds[TAG]; want=set(r['ordinary']+r['Euler']); got=set(); detail={}
    for n in BASE+['SupportFamily40Exact','Nested40Exact']:
        p=HERE/(n+'.json.gz')
        if n.startswith('Support'): x=replay_support(p,ds)
        elif n.startswith('Nested'): x=nested(p,ds)
        elif n.startswith('Compact'): x,_=compact(p,ds,target_filter=TAG)
        else: x=forest(p,ds,target_filter=TAG)
        ss={h for t,h in x if t==TAG};must(not (got&ss),'duplicate h',n,ss&got);got.update(ss)
        if ss: detail[n]=sorted(ss)
    must(len(want)==32 and want==got,'unclosed exact h',sorted(want-got))
    print('PASS complete parent',TAG,'pivot',r['pivot'],'tail',r['tail'],'arithmetic',sum(r['counts'].values()),'remaining',sorted(want-got),'scope',detail,flush=True)

if __name__=='__main__':main()
