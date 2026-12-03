"""Branch-local cold replay of h78 v8 and exact v6 exterior obstruction."""
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Domain import O, registry, seed
from Emitter78 import profile


def check(height):
    assert height in (6,8)
    rows={**seed(78),854308671269:height}
    reg=registry()
    saved=O.owner_registry
    O.owner_registry=lambda:reg
    try:
        z=profile(rows,'exterior')
    finally:
        O.owner_registry=saved
    assert not z['fixed_euler'] and z['coprime']
    assert z['gaps']==[11,77] and z['parity']==[10001]*3
    assert z['unnamed_nonlinear_closed'] and z['named_euler_survivors']==0
    assert not z['interior_coordinates']
    assert z['named_coordinates']==z['free_pairs']==0
    assert len(z['block_pairs'])==3
    if height==8:
        assert z['exterior_coordinates']==233 and not any(z['block_pairs'].values())
    else:
        assert z['exterior_coordinates']==434
        assert list(z['block_pairs'].values())==[13582,8797,0]
        assert list(z['single_representative'].values())==[13582,8797]
    return {'owner_height':height,'status':'PROVED' if height==8 else 'OPEN','details':z}


if __name__=='__main__':
    assert __debug__
    for h in (map(int,sys.argv[1:]) if len(sys.argv)>1 else (8,6)):
        print(json.dumps(check(h)),flush=True)
