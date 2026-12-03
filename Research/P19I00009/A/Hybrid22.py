"""Cold compose the original h6 anchor 22 / secondary 47^16 triple."""
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Split import SPLITS, REPLAY
from Scope import HERE, PAIRED, V, packet, seed
sys.path.insert(0,str(PAIRED))
from BanCost import cost,T

W=HERE/'Work'
P=HERE/'Hybrid22Chains.json.gz'
PARTIAL=HERE/'LateStock.json.gz'
CASE='KGe22x16'
RULES={
    4: (104864017600528002846806915272735069951, (2,6),
        (2127357527,3701498424763,15458581753597,43195983185686618024521855603329410674610736527)),
    6: (118486867889627969568677, (1,2,4,5,6,8,9,10),
        (2127357527,1128264012919,47808302772288912637351,13603501,5278383289,15039918065941192283888082751)),
}


def split(st,p,b,reg):
    ar=V._arithmetic(st)
    assert reg(p) and ar.d%p==0 and p not in dict(st.exact)
    for ch in V._split(st,ar,p,b):
        c=V._arithmetic(ch)
        if c.conflict or c.x*c.d>b or c.sigma>2*c.x:continue
        yield dict(ch.exact)[p], ch, c


def replay(make=False):
    assert __debug__ and REPLAY['replay_bans']()['whole_h6_forbids']==5
    base=packet(PARTIAL)
    stock={k:v for k,v in base['rows'].items() if k.startswith(CASE+'D')}
    pool=base['ecpp'].copy()
    pstock=set(pool)
    extra=json.loads((W/'HistoricalRegistry.json').read_bytes()) if make else packet(P)['ecpp']
    pool.update(extra)
    reg,used=REPLAY['registries'](pool)
    old=T.O.owner_registry
    T.O.owner_registry=lambda:reg
    stats={'stock':{},'prices':{}}
    base_seed=REPLAY['local_seed'](seed(22,16))
    b,st=V._seed(base_seed,reg)
    owner=SPLITS[CASE]
    try:
        for e,ch,_ in split(st,owner,b,reg):
            exact=base_seed+f'exact {owner} {e}\n'
            assert V._seed(exact,reg)[1]==ch
            if e not in RULES:
                name=f'{CASE}D{e}'
                r=V.verify_summary(exact,stock[name],registry=reg,depth_limit=253,collect_open=False)
                assert r.proved and r.open_leaves==0
                stats['stock'][name]=[r.closed_leaves,sha256(stock[name].encode()).hexdigest()]
                continue
            p, expected, candidates=RULES[e]
            got={}
            for j,g,a in split(ch,p,b,reg):
                rr=dict(g.exact)
                assert V._seed(exact+f'exact {p} {j}\n',reg)[1]==g
                cap=(b//a.x).bit_length()+1
                ts=tuple(q for q,h in g.exact if q>cap and a.sigma % q**h != 0)
                hs=tuple(q for q in candidates if a.d%q==0)
                assert ts and all(reg(q) for q in ts+hs)
                hi,lo,_=cost(rr,ts,hints=hs)
                assert min(hi,lo)>b
                got[j]=[len(str(v.numerator//v.denominator))-1 for v in (hi,lo)]
            assert tuple(got)==expected
            stats['prices'][e]=got
    finally:
        T.O.owner_registry=old
    assert set(stock)==set(stats['stock']) and set(stats['prices'])==set(RULES)
    if make:
        P.write_bytes(gzip.compress(json.dumps({'ecpp':{k:pool[k] for k in sorted(used-pstock)}},separators=(',',':')).encode(),mtime=0))
    return {'whole_original_triple':[22,47,16], 'closed':True, **stats}


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--promote',action='store_true')
    a=cli.parse_args()
    print(json.dumps(replay(a.promote),sort_keys=True))
