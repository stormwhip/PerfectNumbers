"""Bind fixed-Euler v3=18/v5=16 and expand two untouched v5 axes in full."""
from pathlib import Path
from Verify import command,subtract
H=Path(__file__).resolve().parent.parent


def apply(r,f):
    d=f['refined_cells']['18,1'];a=d['v3=18'];proof='Continuation/Lead/H1EighteenSixteen.py'
    z=command(H/proof);assert z['scope']==[18,1,3,18,5,16] and z['closed'] and a['coordinate']=='v5'
    a['open']=sorted(subtract(set(a['open']),[16]));a['closed']=sorted(a['closed']+[16]);a['proofs'].append(proof)
    proof='Continuation/Lead/H1Ordinary5.py'
    for e,tail in [(6,1386),(12,1382)]:
        z=command(H/proof,e);key=f'v3={e}';assert e in d['open'] and key not in d and z['scope']==[18,1,e] and z['owner']==5 and z['tail']==tail and len(z['open'])==177
        d[key]=dict(coordinate='v5',open=z['open'],cuts=z['cuts'],tail=tail,proofs=[proof])
    return r,f
