"""Cold proof of original f18.h34: authenticate factors, then exhaust all Euler positions."""
from pathlib import Path
import json
import sys

C=Path(__file__).resolve().parent
sys.path.insert(0,str(C))
import Interior34 as I
import Exterior34Finite as F
from H34FactorScout import authenticate


def verify():
    assert __debug__
    factors,reg=authenticate()
    original=I.O.owner_registry
    inherited=original()
    try:
        I.O.owner_registry=lambda: (lambda p: inherited(p) or reg(p))
        interior=I.run(100000,factors)
        assert json.loads(json.dumps(interior))==json.loads((C/'Interior34FactoredReceipt.json').read_bytes())
        assert interior['named_nonlinear_floor']>=2401 and interior['baseline']==interior['remaining']==0
        exterior=F.run()
        assert exterior==json.loads((C/'Exterior34FiniteReceipt.json').read_bytes())
        assert len(exterior)==8 and all(not x[-1] for x in exterior)
    finally:
        I.O.owner_registry=original
    return dict(cell=[18,34],named_nonlinear_floor=interior['named_nonlinear_floor'],
                unnamed_interior=0, exterior_windows=len(exterior),
                exterior_multipliers=sum(x[2] for x in exterior),
                fermat_passes=sum(x[3] for x in exterior),order_paths=sum(x[4] for x in exterior),closed=True)

if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    print(json.dumps(verify(),indent=2))
