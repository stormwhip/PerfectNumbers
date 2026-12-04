"""Independent acceptance of A's exact anchor-16 i10 stock complements."""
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
    packet=value(path)
    reg=registry(packet)
    prefix=((19,30),(T,2),(Q[2],6))
    out=prod(sigma(q,e) for q,e in prefix)
    assert all(reg(r) for r in (3,5,7,13,43)) and all(out%r==0 for r in (3,13,43))
    for target,three,els in ((5,2,(None,5,13)),(7,4,(None,13))):
        for eu in els:
            rows=[(19,30),*((r,three if r==3 else 1 if r==eu else 2) for r in (3,target,13,43))]
            assert prod(Fraction(sigma(r,e),r**e) for r,e in rows)>2
    z=2346320474383711003267
    used=set()
    for s,tail in ((16,24),(18,22)):
        rows=(*prefix,(A,16),(187304926621,s),(137,10))
        assert all(reg(q) for q,_ in rows) and reg(z)
        hs=split(rows,z)
        assert hs==([2,4,6,8,10],tail,1)
        remaining=[]
        for e in hs[0]:
            key=f'KGe16x{s}I10D{e}'
            if key not in packet['rows']:
                remaining.append(e)
                continue
            child=add(rows,z,e)
            v3=vp(arithmetic(child)[1],3)
            # The proof adds ban 7 itself when needed; inherit exactly the
            # proved parent ban, not the stricter consequence at this child.
            assert vp(arithmetic(rows)[1],3)<3
            s0=seed(child)+'ban 5\n'
            tree=packet['rows'][key]
            result=verify_summary(s0,tree,registry=reg,depth_limit=252,collect_open=False)
            assert result.proved and not result.open_leaves
            print(json.dumps({'component':key,'closed':result.closed_leaves,'sha256':sha256(tree.encode()).hexdigest(),'v3_in':v3}))
            used.add(key)
        assert remaining==[6]
        print(json.dumps({'scope':[2,6,16,s,10],'owner':z,'strict_tail':tail,'remaining':remaining}))
    assert used==set(packet['rows'])


if __name__=='__main__':
    assert len(sys.argv)==2
    main(Path(sys.argv[1]))
