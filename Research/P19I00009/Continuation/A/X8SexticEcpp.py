"""Certified ECPP-funded 3389-axis refinements beyond the 20→19 packet."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import X8SexticPaid as P
from BigPrime import PrimeRegistry

A=1761704046212434183439988097993491513384011631369185019258152416904779
B=254625318384825336981259903085893564745643718513297
C=1844067505088124072734777438088231057806040383953884082868662353934697694172264966791098555329451912557877
H={23:(A,),27:(B,),37:(C,)}


def run():
    D=Path(__file__).resolve().parent;prev=json.loads((D/'X8SexticMoreReceipt.json').read_bytes());h=[22,26,36];assert set(h)<=set(prev['open'])
    bank={}
    for line in (D/'X8MediumChainsDraft.jsonl').read_bytes().splitlines():
        z=json.loads(line);q=z[0][0]
        if q in (A,B,C):bank[str(q)]=z
    R=PrimeRegistry(bank);assert set(bank)==set(map(str,(A,B,C))) and all(R(q) for q in (A,B,C))
    c,f=P.cert,P.F;P.cert=lambda q:R(q) if str(q) in bank else c(q);P.F={d:f.get(d,())+H.get(d,()) for d in set(f)|set(H)}
    try:z=P.run(h)
    finally:P.F,P.cert=f,c
    assert z['scope']==prev['scope'] and z['owner']==prev['owner'] and [r['height'] for r in z['results']]==h
    done=[r['height'] for r in z['results'] if r['closed']];assert done==[26,36]
    return dict(scope=z['scope'],owner=z['owner'],live=prev['open'],closed_heights=done,open=[e for e in prev['open'] if e not in done],results=z['results'],new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');a=p.parse_args();z=run()
    if a.check:assert z==json.loads(Path(__file__).with_name('X8SexticEcppReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
