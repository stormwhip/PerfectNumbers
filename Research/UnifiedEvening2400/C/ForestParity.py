"""Parity on the exact support removed from every frozen forest emission."""
from math import gcd,isqrt,prod
from pathlib import Path
import json,gzip,sys
HERE=Path(__file__).resolve().parent; DEP=HERE.parents[1]/'AstraFinalAfternoon2400/Overnight19222'
sys.path.insert(0,str(DEP));from CheckBounds19222 import lower_bound,state,val,B,floor10

def run():
    packet=json.loads(gzip.decompress((DEP/'Overnight19222.json.gz').read_bytes()));out=[]
    for br in packet['branches'][:3]:
        P=br['prefix'];X,_,_,D=state(P);O=dict(br['owners']);roots=br['roots'];z=D//prod(q**val(D,q) for q in roots)
        assert gcd(z,X*prod(roots)*prod(O))==1
        f=lower_bound(P,roots,O,br['head'],packet['ecpp']);assert floor10(f)==br['floor10']
        # k(z)=z/g^2; F*k(z)/delta<=B for appropriate parity discount delta.
        # delta>1 only when Euler actually saturated at an odd valuation inside z.
        # Then g>=q^((alpha-1)/2). More sharply alpha=1 permits delta<=largest block.
        blocks=[]
        for p,h in P:
            s=(p**(h+1)-1)//(p-1);t=gcd(s,z)
            if t>1:blocks.append(t)
        assert prod(blocks)==z
        fixed=any(h%2 for _,h in P); M=max(blocks)
        G=1 if fixed else M
        def ceil_sqrt_fraction(a,b):
            r=isqrt(a//b);return r+int(r*r*b<a)
        out.append(dict(prefix=P,forest_floor=floor10(f),residual_digits=len(str(z)),max_block_digits=len(str(M)),kernel_limit_if_external=B//f,g_min_if_external=ceil_sqrt_fraction(f*z,B),g_min_all=ceil_sqrt_fraction(f*z,B*G)))
    return out
if __name__=='__main__':
    assert __debug__; print(json.dumps(run(),indent=2))
