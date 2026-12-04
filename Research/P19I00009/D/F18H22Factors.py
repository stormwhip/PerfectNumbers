"""Exact h22 factor accounting for a bounded distinct ECM request."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Survey import R,residual
from BigPrime import prime64

P=42409
R1=529193412122147
C=1203573216821761089575156795439345424609015400672839178835237135728997529610332826098453


def run():
    assert __debug__ and R.SECOND[18]==P and (18,22) in residual()
    n=R.C.sigma(P,22)
    assert n==R1*C and R1<2**64 and prime64(R1)
    w=pow(2,C-1,C);assert w!=1
    return dict(cell=[18,22],sigma=str(n),known_owner=str(R1),remaining_composite=str(C),fermat_base=2,fermat_residue=str(w))

if __name__=='__main__': print(json.dumps(run()))
