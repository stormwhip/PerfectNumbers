"""Bind every h48 reserve survivor's emitter to the large cyclotomic block."""
import json
from pathlib import Path
import sys

C=Path(__file__).resolve().parent
sys.path.insert(0,str(C))
from Exterior48Reserve import blocks, data, FIX, POOL, EXTRA, R, T, S


def verify():
    assert __debug__
    X,D,_,_,_,owners,_,_=data()
    large,unit,small=blocks(owners,D)
    assert unit==1 and large%19!=0 and R.C.sigma(T,18)%large==0
    assert R.C.sigma(S,48)%small==0 and small>1
    # If a single ordinary emitter base is absent from the large anonymous
    # block, its entire input W is disjoint from D/small once named emitters
    # have been ruled out. The remaining odd Euler q is exterior to D.
    # Therefore N >= (X*D/small)*q*W > (2/3)*(X*D/small)*q².
    jdata=json.loads((C/'Exterior48ReserveReceipt.json').read_bytes())['with_parity']
    assert jdata['named_coordinates']==0 and len(jdata['windows'])==30
    checked=[]
    for j,v,a,b in jdata['windows']:
        q0=2*T**j*S**v*int(a)-1
        assert 2*(X*D//small)*q0*q0>=3*R.B
        checked.append((j,v))
    # Every prime r|large has exact order 19 for T (the only order-one
    # exception is r=19, excluded above), so r≡1 mod 38.
    return {'scope':[18,48], 'conditional_on_reserve':True, 'checked':len(checked),
            'emitter_block_digits':len(str(large)), 'small_block_digits':len(str(small)),
            'emitter_residue':[1,38], 'coordinates':checked}

if __name__=='__main__':print(json.dumps(verify()))
