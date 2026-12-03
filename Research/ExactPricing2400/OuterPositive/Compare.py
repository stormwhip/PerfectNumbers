"""Exact ablation counting: reserve-only, direct-owner and finite-head proofs."""
from collections import Counter
from fractions import Fraction
import gzip,json
from pathlib import Path
import sys

H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from Verify import accepts,net_tree
from Caps import valuation,n,need


def compare():
    packet=json.loads(gzip.decompress((H/'Outer.json.gz').read_bytes()))
    counts=Counter(); split=Counter()
    for k,(priced,rs) in packet['roots'].items():
        q=int(k); z=n.sig(q); i,j=valuation(z,n.P),valuation(z,n.S)
        a=[[r,0,{}] for r,h,b in rs]
        need(not accepts(q,i,j,True,Fraction(1)), 'base not in exact old scalar residual')
        # Run after Verify.py: this recount does not duplicate primality
        # validation; it uses the same certified owners with descendants dropped.
        direct=accepts(q,i,j,priced,net_tree(q,a,priced,lambda _:True))
        counts[priced,direct]+=1
        if not direct:split[i,j]+=1
    print('by premium, direct controls',sorted(counts.items()))
    print('split needed within recorded owners',sorted(split.items()),'total',sum(split.values()))


if __name__=='__main__':compare()
