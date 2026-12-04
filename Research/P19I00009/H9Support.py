"""Exact ordinary owner price spectra with fixed Euler and authenticated h9 ban of 3."""
from fractions import Fraction
from math import prod
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent
sys.path[:0]=[str(H),str(H/'C')]
from H9F18 import O,R,T,S,FACTORS
from FixedEuler import calc
from ExactState import state
from PairedPrice import losses


P=3387025885365091


def verify(child=None):
    assert __debug__ and calc(9)['absent_bases']==[3]
    F={19:30,T:18,S:9}; fixed={p for p in FACTORS if p!=2}
    reg=O.owner_registry()
    assert all(reg(p) for p in {*F,*fixed}) and prod(p**e for p,e in FACTORS.items())==R.C.sigma(S,9)
    scope=[18,9]
    if child is not None:
        assert child in (4,6,10)
        F[P]=child; fixed.remove(P); scope+=[P,child]
        from BigPrime import PrimeRegistry
        certs=json.loads((H/'H9F18Registry.json').read_bytes()); proof=PrimeRegistry(certs)
        extra={4:(5,331,624709509420053619197891474710951,127291073185364436221784601),
               6:(54084260063,27915165186808284041578098026738437028937274545625667422235634274642229094524343419),
               10:(23,170347,50713412128015392751136668792744152882385669708984978070123318062303164364212530038410306489589855901016633256677595707298604077790893952896270750081)}[child]
        assert prod(extra)==R.C.sigma(P,child) and all(proof(p) or reg(p) for p in extra)
        fixed.update(extra)
    X,Z,D=state(F); cap=R.B//X; U=R.B//(X*D)
    g,k=(F[p]-R.C.valuation(Z,p) for p in (T,S))
    assert min(T,S)>cap.bit_length()+1
    cols={}
    for p in sorted(fixed):
        c=R.C.valuation(D,p); assert c>0
        out=[]
        for e in range(c+c%2,c+U.bit_length()+1,2):
            if p**(e-c)>U:break
            s=R.C.sigma(p,e)
            if s%3==0 or any(R.C.valuation(Z,r)+R.C.valuation(s,r)>n for r,n in F.items()):continue
            M=T**R.C.valuation(s,T)*S**R.C.valuation(s,S)
            out.append((e,Fraction(p**e,M*M)))
        if not out:return dict(scope=scope, conflict=p,closed=True)
        cols[p]=out
    minima={p:min(z for _,z in out) for p,out in cols.items()}
    bank=losses(T,S,g,k,cap,tuple(sorted(set(F)|fixed|{3})),True)[0]
    raw=Fraction(X*T**(2*g)*S**(2*k),bank)*prod(minima.values())
    spectra={str(p):[e for e,z in out if raw*z<=R.B*minima[p]] for p,out in cols.items()}
    return dict(scope=scope,ordinary_floor=len(str(int(raw)))-1,spectra=spectra,closed=raw>R.B)


if __name__=='__main__':
    for arg in sys.argv[1:] or [None]:
        print(json.dumps(verify(None if arg is None else int(arg)),sort_keys=True),flush=True)
