"""Deduct exact known leaves; preserve all other ordinary and fixed Euler cases."""
from pathlib import Path
from Verify import command,subtract
H=Path(__file__).resolve().parent.parent


def apply(r,f):
    cells=f['refined_cells'];proof='Continuation/F/H10EulerTwo.py';z=command(H/proof);d=cells['12,10'];a=d['axes']['euler']
    assert z['scope']==a['scope']+[int(a['owner']),2] and z['closed'];a['open']=sorted(subtract(set(a['open']),[2]));a['closed']=sorted(a['closed']+[2]);d['proofs'].append(proof)
    proof='Continuation/F/ExtraUpperCuts.py'
    for first,h in [(12,8),(12,40),(18,2),(18,4)]:
        z=command(H/proof,first,h);a=cells[f'{first},{h}'];assert z['scope']==[first,h] and z['owner']==int(a['owner']);cut=z['excluded']
        assert [w['scope'] for w in z['leaves']]==[z['scope']+[z['owner'],e] for e in cut] and all(w['closed'] for w in z['leaves'])
        a['open']=sorted(subtract(set(a['open']),cut));a['closed']=sorted(a['closed']+cut);a.setdefault('proofs',[]).append(proof)
    proof='Continuation/F/H14FourTail.py';a=cells['12,14'];z=command(H/proof);path=[2,4];assert z['scope']==[12,14,*[v for p,e in zip(a['owners'],path) for v in (int(p),e)]] and z['closed']
    a['open_paths'].remove(path);a['closed_paths'].append(path);a['proofs'].append(proof)
    return r,f
