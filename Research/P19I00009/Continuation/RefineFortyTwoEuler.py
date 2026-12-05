"""Remove h42 primary-one secondary 6,10,12. Do not remove its residual square."""
from pathlib import Path
from Verify import command,subtract


def apply(r,f):
    d=f['refined_cells']['12,42'];a=d['owner=1'];assert a['open']==[2,6,10,12]
    proof='Continuation/F/H42EulerResidual.py'
    for e in [6,10,12]:
        z=command(Path(__file__).resolve().parent.parent/proof,e);s=[12,42,int(d['owner']),1,int(a['owner']),e]
        assert z['scope']==s and z['closed'];assert [v['scope'] for v in z['leaves']]==[s+[z['split']['owner'],k] for k in z['split']['spectrum']]
    a['open']=sorted(subtract(set(a['open']),[6,10,12]));a['closed']=sorted(a['closed']+[6,10,12]);a['proofs'].append(proof);return r,f
