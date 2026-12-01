"""Cold independent reconciliation of the complete 42,2,66 parent closure."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from DomainCore import HERE, RES, must, make
from VerifyBatch import replay as run_forest, load
from ShortSplit import replay as run_nested
from VerifyCompact import data

TAG='42,2,66'
WHITELIST={
    'ForestWave2.json.gz':{48},
    'ForestWave3a.json.gz':{45,46},
    'ShortParents.json.gz':{24,33,34,37,40,42},
    'ShortDeep.json.gz':{13},
    'AdaptiveShort.json.gz':{10,25,28,30,36},
    'AdaptiveShort2.json.gz':{4,6,9},
    'AdaptiveShort3b.json.gz':{22},
    'OrdinaryShort.json.gz':{18},
    'Public66Ordinary.json.gz':{12,16},
}


def main():
    input=load(HERE/'Domains.json')
    regenerated=make(input['sieve_exclusive'],input['extra_primes'])
    must(regenerated==input,'initial domain arithmetic mismatch')
    domain=data(); d=domain[TAG]
    floor=set(d['ordinary'])|set(d['Euler'])
    seen=set()
    for filename,expected in WHITELIST.items():
        trials=run_forest(HERE/filename,domain,target_filter=TAG)
        actual={h for t,h in trials if t==TAG}
        must(actual==expected and not seen&actual,'incorrect or overlapping parent proof',filename,actual,expected)
        seen.update(actual)
    nested=run_nested(HERE/'Euler66Exact.json.gz',domain)
    must(nested=={(TAG,1)} and 1 not in seen,'Euler cell not closed exhaustively',nested)
    seen.add(1)
    must(seen==floor and len(seen)==23,'exponent omission',floor-seen)
    must(d['tail']==101 and sum(d['counts'].values())==77,'tail accounting')
    print('PASS whole parent',TAG,'first pivot',d['pivot'],'included exact exponents',sorted(seen),
          'remaining',sorted(floor-seen),'arithmetic rejected',sum(d['counts'].values()),'strict tail',d['tail'],flush=True)

if __name__=='__main__':main()
