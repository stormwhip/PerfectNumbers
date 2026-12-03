"""Close exactly the h78 branch v_854308671269=10 and project prior complement."""
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Domain import O, registry, seed
from Emitter78 import profile
from PriceGraft78 import verify

HERE=Path(__file__).resolve().parent

if __name__=='__main__':
    assert __debug__
    r=registry()
    rows={**seed(78),854308671269:10}
    O.owner_registry=lambda:r
    z=profile(rows,'exterior')
    assert not z['fixed_euler'] and z['coprime']
    assert z['gaps']==[11,77] and z['parity']==[10001,10001,5171]
    assert z['unnamed_nonlinear_closed'] and z['named_euler_survivors']==0
    assert not z['interior_coordinates']
    assert z['exterior_coordinates']==215 and z['named_coordinates']==z['free_pairs']==0
    assert len(z['block_pairs'])==3 and not any(z['block_pairs'].values())
    prior=verify(json.loads((HERE/'Packets/H78PriceGraft.json').read_bytes()))
    old=prior['open_prefixes']
    assert old==[((854308671269,e),) for e in (2,4,6,8,10)]
    print(json.dumps(dict(closed_prefix=old[-1],open_prefixes=old[:-1],details=z)))
