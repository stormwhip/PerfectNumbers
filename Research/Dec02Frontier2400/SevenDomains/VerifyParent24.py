"""Exact parent reconciliation; fail unless all 34 surviving first h are closed."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from DomainCore import HERE,make,must
from VerifyBatch import load,replay as forest
from VerifyCompact import verify as compact
from SupportSplit import replay_support
from ShortSplit import replay as nested

TAG='42,2,24'
BASE=['Compact45','ForestWave2','ForestWave3a','ForestWave5','ForestWave6']

def main():
    d=load(HERE/'Domains.json'); full=make(d['sieve_exclusive'],d['extra_primes']); must(full==d,'exact input domain mismatch')
    ds=d['records']; cut=ds[TAG]; want=set(cut['ordinary'])|set(cut['Euler']); got=set(); details={}
    for n in BASE+['SupportFamily24Exact','Nested24H2Exact']:
        p=HERE/(n+'.json.gz');
        if n.startswith('Support'): x=replay_support(p,ds)
        elif n.startswith('Nested'): x=nested(p,ds)
        elif n.startswith('Compact'): x,_=compact(p,ds,target_filter=TAG)
        else: x=forest(p,ds,target_filter=TAG)
        hs={h for t,h in x if t==TAG}; must(not hs&got,'duplicated exact exponent',n,hs&got)
        got.update(hs);details[n]=sorted(hs)
    must(got==want and len(got)==34,'top scope incomplete',sorted(want-got))
    print('PASS complete parent',TAG,'first pivot',cut['pivot'],'tail',cut['tail'],'arithmetic',sum(cut['counts'].values()),'remaining',sorted(want-got),'scope',details,flush=True)

if __name__=='__main__':main()
