"""Exact whole h32 candidate: one remaining anonymous carrier and two return targets."""
from itertools import product
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H32Preflight import S,T,verify
from H32Interior import run as interior
from C.Emitter48Topup import residues,root


def run():
    assert __debug__
    left=interior(fully=True)
    assert left['initial_pairs']==left['remaining_pairs']==0 and left['named_nonlinear_floor']>=2401
    Z,budget,shapes=verify(fully=True,domains=True)
    assert Z%19 and all(Z%a for a in range(39,10001,38))
    # Every prime factor of Z has order 19, hence lies in 1 mod 38.
    out=dict(scope=[18,32],merged_returns=len(shapes),classes=0,divisions=0,open=[])
    for (i,u),q0 in sorted(shapes.items()):
        a,b=T**i,S**u; H=a*b
        hi=budget//q0
        assert 2*q0*H>3*Z and 0<hi//Z<H
        a_inv=pow(a,-1,b)
        for e in range(2,hi.bit_length()+1,2):
            if 10001**e>hi:break
            lo=max(10001,root(2*q0*H//3,e)+1)
            top=min(hi//Z,root(hi,e))
            if lo>top:continue
            A=residues(T,i,e) if i else (0,)
            B=residues(S,u,e) if u else (0,)
            out['classes']+=len(A)*len(B)
            for x,y in product(A,B):
                r=x+a*((y-x)*a_inv%b)
                if not lo<=r<=top or r%38!=1:continue
                out['divisions']+=1
                if Z%r==0:out['open'].append([i,u,e,r])
    out['closed']=not out['open']
    return out


if __name__=='__main__':
    z=run()
    if '--check' in sys.argv:
        assert z['closed'] and z==json.loads((HERE/'H32TopupReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
