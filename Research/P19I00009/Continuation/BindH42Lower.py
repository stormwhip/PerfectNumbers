"""Attach the two low fixed-Euler h42 nested axes and authenticated ordinary spectra."""
from pathlib import Path
from Verify import command,subtract
H=Path(__file__).resolve().parent.parent


def axis(z,base,proof):
    ax=z['split'];p=ax['owner'];cut=z['closed'];sp=ax['spectrum'];assert z['scope']==base
    assert [x['scope'] for x in z['leaves']]==[base+[p,e] for e in cut] and all(x['closed'] for x in z['leaves'])
    return dict(owner=str(p),open=sorted(subtract(set(sp),cut)),closed=cut,tail=ax['first_unaffordable'],proofs=[proof])


def apply(r,f):
    d=f['refined_cells']['12,42'];b=d['owner=1'];assert b['open']==[2];s=[12,42,int(d['owner']),1,int(b['owner']),2]
    proof='Continuation/F/H42EulerLow.py';z=command(H/proof);a=axis(z,s,proof);a['owner=2']=axis(z['second'],s+[int(a['owner']),2],proof);b['owner=2']=a
    proof='Continuation/F/H42OrdinaryResidual.py'
    for e in [16,8,6]:
        z=command(H/proof,e);s=[12,42,int(d['owner']),e];assert e in d['open'];a=axis(z,s,proof)
        if not a['open']:
            d['open'].remove(e);d['closed']=sorted(d['closed']+[e]);d['proofs'].append(proof)
        else:d[f'owner={e}']=a
    return r,f
