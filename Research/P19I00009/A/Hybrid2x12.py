"""Cold strict-price refinements on the two remaining anchor-2 x12 children."""
import gzip
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Split import SPLITS, REPLAY
from Scope import HERE, PAIRED, V, packet, seed
sys.path.insert(0,str(PAIRED))
from BanCost import cost,T

W=HERE/'Work'
P=HERE/'Price2x12Chains.json.gz'
PARTIAL=HERE/'LateStock.json.gz'
CASE='KGe2x12'
FRESH={
    '1/6': (4582113803351462587721877512966883791127974348060571295215167700255967812930882870123334374183870426992014779705538071671438388296839277,),
}
RULES={
    1: (126890967297233539684541, (2,6,8,10,12,16,18,20,22),
        (306463,418699,2146909,4687039969951093,595551519813274543,1478243295823077539672966479)),
    2: (394294563260266765340774290421166497466281856973609780814779, (2,4,6,8),
        (306463,418699,10797109159,1187962900783,4687039969951093,620028665425835620056541,1478243295823077539672966479)),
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
    use={'ecpp':{}} if make else packet(P)
    pool=base['ecpp'].copy()
    pstock=set(pool)
    pool.update(json.loads((W/'HistoricalRegistry.json').read_bytes()) if make else use['ecpp'])
    reg,used=REPLAY['registries'](pool)
    old=T.O.owner_registry
    T.O.owner_registry=lambda:reg
    stats={'stock':{},'prices':{},'open':{}}
    base_seed=REPLAY['local_seed'](seed(2,12))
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
                stats['stock'][name]=r.closed_leaves
                continue
            p, expected, candidates=RULES[e]
            got=[]; opens=[]; prices={}
            for j,g,a in split(ch,p,b,reg):
                rr=dict(g.exact)
                assert V._seed(exact+f'exact {p} {j}\n',reg)[1]==g
                got.append(j)
                if j==2:
                    opens.append(j)
                    continue
                cap=(b//a.x).bit_length()+1
                ts=tuple(q for q,h in g.exact if q>cap and a.sigma % q**h != 0)
                keys=f'{e}/{j}'
                hs=tuple(q for q in candidates+FRESH.get(keys,()) if a.d%q==0)
                assert ts and all(reg(q) for q in ts+hs)
                hi,lo,_=cost(rr,ts,hints=hs)
                assert min(hi,lo)>b
                prices[j]=[len(str(v.numerator//v.denominator))-1 for v in (hi,lo)]
            assert tuple(got)==expected
            stats['prices'][e]=prices
            stats['open'][e]=opens
    finally:
        T.O.owner_registry=old
    assert set(stock)==set(stats['stock']) and set(stats['prices'])==set(RULES)
    if make:
        P.write_bytes(gzip.compress(json.dumps({'ecpp':{k:pool[k] for k in sorted(used-pstock)}},separators=(',',':')).encode(),mtime=0))
    return {'original_triple':[2,719850697,12], 'closed':not any(stats['open'].values()), **stats}


if __name__=='__main__':
    print(json.dumps(replay('--promote' in sys.argv[1:]),sort_keys=True),flush=True)
