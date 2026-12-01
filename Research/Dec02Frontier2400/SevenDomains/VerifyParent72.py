"""Cold recomputation of the exact parent domain and a complete 25-cell reconciliation."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from DomainCore import HERE, must, make
from VerifyBatch import load, replay as forest
from VerifyCompact import verify as compact
from ShortSplit import replay as nested
from SupportSplit import replay_support as support

TAG='42,2,72'
WHITELIST={
    'Compact45.json.gz':{41},
    'ForestWave3a.json.gz':{42},
    'ForestWave4.json.gz':{37,40},
    'ShortParents.json.gz':{5,21,25,30,32,33,36,38},
    'ShortDeep.json.gz':{13,20,22,26},
    'AdaptiveShort2.json.gz':{28},
    'AdaptiveShort3a.json.gz':{12},
    'Euler72.json.gz':{1},
    'OrdinaryShort.json.gz':{8,16},
    'Public72H10.json.gz':{10},
    'Nested72Complete.json.gz':{6},
    'Support72H18.json.gz':{18},
    'Nested72H2Exact.json.gz':{2},
}


def main():
    certificate=load(HERE/'Domains.json')
    regenerated=make(certificate['sieve_exclusive'],certificate['extra_primes'])
    must(regenerated==certificate,'initial domain arithmetic mismatch')
    domain=regenerated['records']; rec=domain[TAG]
    needed=set(rec['ordinary'])|set(rec['Euler']); seen=set()
    for name,expected in WHITELIST.items():
        p=HERE/name
        if name.startswith('Compact'): trials,_=compact(p,domain,target_filter=TAG)
        elif name.startswith('Nested'): trials=nested(p,domain)
        elif name.startswith('Support'): trials=support(p,domain)
        else: trials=forest(p,domain,target_filter=TAG)
        found={h for t,h in trials if t==TAG}
        must(found==expected and not seen&found,'incorrect or overlapping parent proof',name,found,expected)
        seen.update(found)
    must(seen==needed and len(seen)==25,'exponent omission',needed-seen)
    must(rec['tail']==93 and sum(rec['counts'].values())==67,'tail accounting')
    print('PASS whole parent',TAG,'first pivot',rec['pivot'],'included exact exponents',sorted(seen),
          'remaining',sorted(needed-seen),'arithmetic rejected',sum(rec['counts'].values()),'strict tail',rec['tail'],flush=True)

if __name__=='__main__': main()
