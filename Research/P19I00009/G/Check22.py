"""Independent exact partition and stock acceptance of A's anchor22/47^16 hybrid."""
from fractions import Fraction
from hashlib import sha256
import json
from math import prod
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from Rebuild import A,Q,T,add,arithmetic,registry,seed,sigma,split,value,verify_summary,vp


def main(path):
    assert __debug__
    stock=value(path/'LateStock.json.gz')
    chains=path/'Hybrid22Chains.json.gz'
    ep=value(chains) if chains.exists() else {'ecpp':value(path/'Work/HistoricalRegistry.json')}
    reg=registry(stock,ep)
    prefix=((19,30),(T,2),(Q[2],6))
    original=(*prefix,(A,22),(47,16))
    owner=7550870927
    assert all(reg(q) for q,_ in original) and reg(owner)
    hs,tail,c=split(original,owner)
    assert (hs,tail,c)==(list(range(2,31,2)),64,1)
    out=prod(sigma(q,e) for q,e in prefix)
    assert all(reg(r) for r in (3,5,13,43)) and all(out%r==0 for r in (3,13,43))
    for eu in (None,5,13):
        rs=[(19,30),*((r,1 if r==eu else 2) for r in (3,5,13,43))]
        assert prod(Fraction(sigma(r,e),r**e) for r,e in rs)>2
    prices={4:104864017600528002846806915272735069951,6:118486867889627969568677}
    got={}
    subs={}
    for h in hs:
        child=add(original,owner,h)
        assert vp(arithmetic(child)[1],3)==1
        if h in prices:
            p=prices[h]
            assert reg(p)
            subs[h]=split(child,p)
            continue
        tag=f'KGe22x16D{h}'
        tree=stock['rows'][tag]
        result=verify_summary(seed(child)+'ban 5\n',tree,registry=reg,depth_limit=253,collect_open=False)
        assert result.proved and not result.open_leaves
        got[tag]=[result.closed_leaves,sha256(tree.encode()).hexdigest()]
        print(json.dumps({'component':tag,'native':got[tag]}),flush=True)
    assert set(got)=={k for k in stock['rows'] if k.startswith('KGe22x16D')}
    assert subs[4][0]==[2,4,6] and subs[6][0]==[1,2,4,5,6,8,9,10]
    # The arithmetic-only split retains D4/4. It forces 5 and therefore
    # disappears in A's support-aware split, independently of F's price.
    branch4=add(original,owner,4)
    ban_conflict=[e for e in subs[4][0] if arithmetic(add(branch4,prices[4],e))[1]%5==0]
    assert ban_conflict==[4]
    print(json.dumps({'scope':[2,6,22,47,16],'owner':owner,'full_tail':tail,
                      'stock_closed':sum(c for c,_ in got.values()),'arithmetic_domains':subs,
                      'D4_heights_pruned_by_local_ban5':ban_conflict}))


if __name__=='__main__':
    assert len(sys.argv)==2
    main(Path(sys.argv[1]))
