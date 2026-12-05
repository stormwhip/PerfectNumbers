"""Typed exact P⁴ closure, conditional on all three matched carrier checks succeeding."""
import json,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6OtherNested import P,OWN,AX
from H6OtherDeep import JAX,OUT
from LowPacket import child


def combine(a,lins,deep=None):
    assert __debug__;x=[18,6,P,4];q=OWN[4];tail,axis=AX[4]
    assert (a['scope'],a['owner'],a['strict_naked_tail'],a['initial'],a['remaining'])==(x,q,tail,axis,[2,4,6])
    assert a['excluded']==[8,10,12,14,16,18];old=a['results'];vals={2:2429,4:2512,6:2614}
    ks=(2,4,6) if deep is None else (4,6)
    if deep is not None:
        t,jaxis=JAX[4];j=OUT[4][-1]
        assert (deep['scope'],deep['owner'],deep['strict_naked_tail'],deep['initial'],deep['excluded'],deep['remaining'],deep['closed'])==(x+[q,2],j,t,jaxis,jaxis,[],True)
    assert [b['scope'] for b in lins]==[x+[q,k] for k in ks]
    for b,k in zip(lins,ks):
        z=[u for u in old if u['scope']==b['scope']];assert len(z)==1 and z[0]['other_floor']==vals[k] and z[0]['counts']['exterior_named']==0
        assert z[0]['strict_roles']==['exterior_named','other'] and not z[0]['closed']
        assert b['closed'] and b['closed_exterior'] and b['closed_interior'] and b['tested']==b['interior_remaining']==0
        assert b['raw_floor']=={2:2631,4:2623,6:2725}[k]
        if 'polynomials' in b:assert k==4 and b['polynomials']==dict(boxes=22,verified=46,pending=[],roots=0,closed_role=True)
        else:assert b['scan']['closed']
    return dict(scope=x,owner=q,strict_naked_tail=tail,initial=axis,excluded=axis,remaining=[],closed=True)


def run():
    with ThreadPoolExecutor(max_workers=2) as ex:
        a=ex.submit(child,'H6OtherNested.py','--price','4',*map(str,reversed(AX[4][1])))
        deep=ex.submit(child,'H6OtherDeep.py','--price','4','9','8','6','5','4','2','1')
        b=ex.submit(child,'H6P4Q4Bands.py')
        c=ex.submit(child,'H6OtherNestLinear.py','4','6','--scan')
        return combine(a.result(),(b.result(),c.result()),deep.result())

if __name__=='__main__':
    z=run();assert z==json.loads((HERE/'H6P4WholeReceipt.json').read_bytes());print(json.dumps(z,sort_keys=True))
