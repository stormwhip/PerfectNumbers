"""Join compulsory nested-axis exact siblings for A=6 and A=8 under R^6."""
import argparse,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6R6Nested import A,KEY,FACT,AX
from LowPacket import child


def run(es):
    assert __debug__ and es==sorted(set(es)) and set(es)<={4,6,8}
    out=[]
    for e in es:
        Q=FACT[e][-1];key=KEY+[A,e];tail,initial=AX[e]
        a=child('H6R6Nested.py',str(e),*map(str,reversed(initial)), '--stock')
        assert a['scope']==key and a['owner']==Q and a['initial']==initial and a['strict_naked_tail']==tail
        live=[4,6] if e==4 else [2]
        assert a['remaining']==live and a['excluded']==[k for k in initial if k not in live]
        for k in live:
            v=[z for z in a['results'] if z['scope']==key+[Q,k]];assert len(v)==1
            z=v[0];assert z['other_floor']=={(4,4):2610,(4,6):2696,(6,2):2606,(8,2):2610}[e,k] and z['strict_roles']==['exterior_named','other'] and z['counts']['exterior_named']==0
            b=child('H6R6Linear.py',str(e),str(k),'--check-nested');assert b['scope']==key+[Q,k]
            assert b['inside']['closed'] and b['exterior']==[[0,0]]*4
        out.append(dict(scope=key,owner=Q,strict_naked_tail=tail,excluded=initial,remaining=[],closed=True))
    return dict(scope=KEY,owner=A,excluded=es,results=out,closed=False,whole_second_cells_closed=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('e',type=int,nargs='+');a=p.parse_args()
    z=run(a.e)
    if a.e==[6,8]:assert z==json.loads((HERE/'H6R6AWholeReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
