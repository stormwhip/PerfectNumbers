"""Independent complete or partial acceptance of the anchor=2, second=10 split."""
from fractions import Fraction
from hashlib import sha256
import json
from math import prod
from pathlib import Path
import re
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from Rebuild import A,Q,T,add,arithmetic,registry,seed,sigma,split,value,verify_summary,vp


def main(path):
    assert __debug__
    packet=value(path)
    reg=registry(packet)
    prefix=((19,30),(T,2),(Q[2],6))
    rows=(*prefix,(A,2),(719850697,10))
    owner=182112525667939520774413563504779018430819742067
    assert all(reg(q) for q,_ in rows) and reg(owner)
    heights,tail,prepaid=split(rows,owner)
    assert (heights,tail,prepaid)==([2,4,6,8,10,12],26,1)
    out=prod(sigma(q,e) for q,e in prefix)
    assert all(reg(r) for r in (3,5,13,43)) and all(out%r==0 for r in (3,13,43))
    for eu in (None,5,13):
        hs=[(19,30),*((r,1 if r==eu else 2) for r in (3,5,13,43))]
        assert prod(Fraction(sigma(r,e),r**e) for r,e in hs)>2
    checked={}
    for name,tree in packet['rows'].items():
        key=re.fullmatch(r'KGe2x10D(\d+)',name)
        if key is None:
            continue
        j=int(key[1]);assert j in heights and j not in checked
        child=add(rows,owner,j)
        assert vp(arithmetic(child)[1],3)==2
        result=verify_summary(seed(child)+'ban 5\n',tree,registry=reg,depth_limit=253,collect_open=False)
        assert result.proved and not result.open_leaves
        checked[j]=[result.closed_leaves,sha256(tree.encode()).hexdigest()]
        print(json.dumps({'valuation':j,'closed':checked[j][0],'sha256':checked[j][1]}),flush=True)
    missing=sorted(set(heights)-set(checked))
    print(json.dumps({'scope':[2,6,2,719850697,10],'owner':owner,'prepaid':prepaid,
                      'bare_tail':tail,'certified':checked,'remaining':missing,'whole_triple_closed':not missing}))


if __name__=='__main__':
    assert len(sys.argv)==2
    main(Path(sys.argv[1]))
