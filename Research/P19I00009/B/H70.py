"""Exact h70 analytic transfer, with authenticated owner-specific hints."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import Emitter78 as V
from Domain import BASE,E,O,R,registry,seed

EXTRA=(10651,30389)


def profiles(heights):
    reg=registry();initial=seed(70)
    p=BASE[1]
    saved_hints=V.HINTS;saved_reg=O.owner_registry
    V.HINTS=(*saved_hints,*EXTRA)
    O.owner_registry=lambda:reg
    try:
        for a in heights:
            rows={**initial,p:a} if a else initial
            pre=V.profile(rows,False)
            print(json.dumps({'owner_height':a,'budget':pre}),flush=True)
            yield {'owner_height':a,'screens':V.profile(rows,True if any(e%2 for e in rows.values()) else 'exterior')}
    finally:
        V.HINTS=saved_hints
        O.owner_registry=saved_reg


if __name__=='__main__':
    assert __debug__
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('heights',type=int,nargs='*',default=[0])
    cli.add_argument('--spectrum',action='store_true')
    a=cli.parse_args()
    if a.spectrum:
        r=registry();rows=seed(70);O.owner_registry=lambda:r
        print(json.dumps({'spectrum':E.split(rows,BASE[1])}))
    else:
        for value in profiles(a.heights):print(json.dumps(value),flush=True)
