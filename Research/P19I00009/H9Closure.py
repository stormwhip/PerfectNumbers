"""Bind the original fixed-Euler h9 cell to every live exponent of its forced owner."""
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from H9Support import P,verify


def run():
    assert __debug__
    parent=verify()
    assert parent['scope']==[18,9] and not parent['closed']
    heights=parent['spectra'][str(P)]
    assert heights==[4,6,10]
    children=[verify(e) for e in heights]
    assert all(s['scope']==[18,9,P,e] for s,e in zip(children,heights))
    return dict(scope=[18,9],owner=str(P),heights=heights,
                floors=[z.get('ordinary_floor') for z in children],
                open=[e for z,e in zip(children,heights) if not z['closed']],
                closed=all(z['closed'] for z in children))


if __name__=='__main__':
    out=run()
    if '--check' in sys.argv:
        assert out['closed'] and out==json.loads((H/'H9ClosureReceipt.json').read_bytes())
    print(json.dumps(out,sort_keys=True))
