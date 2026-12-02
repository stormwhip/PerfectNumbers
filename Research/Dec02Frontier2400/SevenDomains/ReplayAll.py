"""Reconcile new exact-cell receipts without double counting or inferring parent closure."""
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from VerifyCompact import data, verify
from VerifyBatch import load, replay
from DomainCore import HERE, must


def main():
    domain=data(); universe={(tag,h) for tag,r in domain.items() for h in r['ordinary']+r['Euler']}
    closed,_=verify(HERE/'Compact45.json.gz',domain)
    default=['ForestWave2.json.gz','ForestWave3a.json.gz','CompactAtom.json.gz',
             'ForestWave4.json.gz','ShortParents.json.gz','ShortDeep.json.gz',
             'AdaptiveShort.json.gz','AdaptiveShort2.json.gz',
             'AdaptiveShort3a.json.gz','AdaptiveShort3b.json.gz','ForestWave5.json.gz',
             'Euler72.json.gz','OrdinaryShort.json.gz','ForestWave6.json.gz',
             'Public66Ordinary.json.gz','Euler66Exact.json.gz','Public72H10.json.gz',
             'Nested72Complete.json.gz','Support72H18.json.gz','Nested72H2Exact.json.gz',
             'SupportFamily24Exact.json.gz','Nested24H2Exact.json.gz',
             'SupportFamily40Exact.json.gz','Nested40Exact.json.gz',
             'SupportFollowingNulls.json.gz','Nested22IsolatedExact.json.gz']
    for name in (sys.argv[1:] or default):
        must(Path(name).name==name,'local receipt basename')
        if name.startswith('Compact'):
            accepted,_=verify(HERE/name,domain)
        elif name in ('Euler66Exact.json.gz','Nested72Complete.json.gz','Nested72H2Exact.json.gz','Nested24H2Exact.json.gz','Nested40Exact.json.gz','Nested22IsolatedExact.json.gz'):
            from ShortSplit import replay as check_split
            p=HERE/name
            accepted=check_split(p,domain)
            must(accepted=={(r['tag'],r['h']) for r in load(p)['records']},'incomplete split as closure receipt',name)
        elif name.startswith('Support'):
            from SupportSplit import replay_support
            accepted=replay_support(HERE/name,domain)
            must(bool(accepted),'incomplete support as closure receipt',name)
        else:
            accepted=set(replay(HERE/name,domain))
        must(not accepted&closed,'duplicate cell across receipts',accepted&closed)
        closed|=accepted
    must(closed<=universe,'outside initial domain')
    left=universe-closed
    parents=sorted({tag for tag,_ in left})
    ordinary=sum(h%2==0 for _,h in left)
    e=len(left)-ordinary
    print('PASS union initial',len(universe),'excluded',len(closed),'retained',len(left),
          'ordinary',ordinary,'Euler',e,'whole parents closed',len(domain)-len(parents))

if __name__=='__main__': main()
