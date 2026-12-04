"""Cold exact three-receiver closure of h72 owner height eight."""
import json
from math import prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Domain import BASE,E,O,R,registry,seed
from Emitter78 import HINTS
from H72 import spectrum
from Linear import cost

HERE=Path(__file__).resolve().parent
P=BASE[1]
FACT=(7,19,646981,4024507,40043070799,11149804207,40568503867246440231841,45235464401387197426890170664283552147)

if __name__=='__main__':
    assert __debug__ and 8 in spectrum()
    predecessor=json.loads((HERE/'Packets/H72OwnerHigh.json').read_bytes())
    assert predecessor['h']==72 and predecessor['owner']==P
    assert predecessor['exact_spectrum']==spectrum()
    open_=sorted(set(predecessor['exact_spectrum'])-set(predecessor['closed']))
    assert open_==[2,4,6,8,10,12]
    r=registry((HERE/'Packets/H72V8Primes.json',))
    O.owner_registry=lambda:r
    assert len(set(FACT))==len(FACT) and all(r(p) for p in FACT)
    assert prod(FACT)==R.C.sigma(P,8)
    rows={**seed(72),P:8};X,out,D=E.state(rows)
    targets=(R.T,R.SECOND[12],P)
    assert min(targets)>(R.B//X).bit_length()+1
    gaps=[rows[p]-R.C.valuation(out,p) for p in targets]
    assert gaps==[11,71,7]
    assert r(4737847) and D%4737847==0
    owners=sorted(p for p in set(O.primes(3000))|set(HINTS)|set(FACT)|{4737847} if D%p==0)
    assert len(owners)==9 and all(r(p) for p in owners)
    z=cost(rows,targets,owners)
    assert z is not None and min(z)>R.B
    floors=[len(str(v.numerator//v.denominator))-1 for v in z]
    assert floors==[2899,2502]
    print(json.dumps(dict(h=72,closed_prefix=[P,8],gaps=gaps,owners=len(owners),floors=floors,
                          open=[a for a in open_ if a!=8])),flush=True)
