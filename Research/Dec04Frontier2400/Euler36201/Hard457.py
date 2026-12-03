"""Non-proof diagnostics: exact hard q457 branch and disjoint ordinary floors."""
import json
from math import prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Replay import seed
from BigPrime import prime64
from Verify import _seed,_arithmetic,_split,_size,_vp


def main():
    assert __debug__
    B,s=_seed(seed(102,201,457)); a=_arithmetic(s)
    u=next(z for z in _split(s,a,46663,B) if dict(z.exact)[46663]==2)
    v=next(z for z in _split(u,_arithmetic(u),34297,B) if dict(z.exact)[34297]==4)
    outputs={46663:(2,(3,21163,34297)),34297:(4,(594641,2326924790821))}
    for p,(e,fs) in outputs.items():
        assert all(prime64(q) for q in fs) and prod(fs)==(p**(e+1)-1)//(p-1)
    reports=[]
    for row,direct,ordinary in ((s,2220,2225),(u,2233,2243),(v,2265,2293)):
        r=_arithmetic(row); assert not r.conflict
        qs=[q for q in (229,1213,21163,594641,2326924790821) if r.d%q==0]
        assert len(set(qs))==len(qs) and set(qs).isdisjoint(dict(row.exact))
        assert all(prime64(q) and _vp(r.d,q)[0]==1 for q in qs)
        low=_size(row,r,qs)
        assert low==r.x*r.d*prod(qs)
        assert 10**direct<=r.x*r.d<10**(direct+1)
        assert 10**ordinary<=low<10**(ordinary+1) and low<B
        reports.append({'exact':row.exact,'distinct_forced_ordinary':qs,'direct_floor10':direct,'ordinary_floor10':ordinary})
    # Stock joint-cyclo uses the loose surrogate 5^1370 for order>1.
    # Order one needs at least 915^456 (already too big). For order>1,
    # 1370 is attainable only at order 3; 5 is not a cubic root modulo 457.
    # All other eligible bases are >=17 by the exact bans and fixed rows.
    spare=B//_arithmetic(s).x
    assert 457-1==8*3*19 and 3*457-1==1370
    assert 5**1370<=spare<17**1370 and spare<915**456 and spare<5**(19*457-1)
    assert pow(5,3,457)!=1 and {3,7,11,13}<=s.ban|dict(s.exact).keys()
    print(json.dumps({'status':'OPEN_DIAGNOSTIC_ONLY','asset':reports,
                      'ramification_gate':{'stock_order_gt1_surrogate':[5,1370],
                          'surrogate_affordable':True,'genuine_ramification_affordable':False}},indent=2))


if __name__=='__main__':main()
