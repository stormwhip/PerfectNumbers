"""Exact cyclotomic factors plus a compositeness obstruction for f18/h20."""
import json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Survey import R,residual
from BigPrime import prime64

P=42409
PARTS={3:(3,13,223,206803),7:(43,2890091,34695907,1349274194381),21:(421,)}
N=80390373593831796499040533647659770831647312206677021


def run():
    assert __debug__ and R.SECOND[18]==P and (18,20) in residual()
    blocks={3:R.C.sigma(P,2),7:R.C.sigma(P,6)}
    full=R.C.sigma(P,20)
    blocks[21],rem=divmod(full,prod(blocks.values())); assert rem==0
    assert all(prime64(r) for fs in PARTS.values() for r in fs)
    assert all(prod(PARTS[k])==blocks[k] for k in (3,7))
    assert prod(PARTS[21])*N==blocks[21]
    w=pow(2,N-1,N); assert w!=1
    return dict(cell=[18,20],sigma=str(full),blocks={k:str(v) for k,v in blocks.items()},known=PARTS,
                unresolved_composite=str(N),fermat_base=2,fermat_residue=str(w))

if __name__=='__main__':print(json.dumps(run()))
