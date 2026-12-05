"""Discharge all six residual paths under the h42 primary Euler prime."""
from pathlib import Path
from Verify import command
H=Path(__file__).resolve().parent.parent


def apply(r,f):
    d=f['refined_cells']['12,42'];b=d['owner=1'];a=b['owner=2'];c=a['owner=2'];assert b['open']==[2] and a['open']==[2,6,8,10] and c['open']==[2,4,6]
    s=[12,42,int(d['owner']),1,int(b['owner']),2];p=int(a['owner']);u=int(c['owner']);proof='Continuation/F/H42EulerReturns.py';triple='Continuation/F/H42EulerTripleSquare.py'
    for seq in [(6,),(8,),(2,2),(2,4),(2,6)]:
        path=s+[p,seq[0]]+([u,seq[1]] if len(seq)==2 else [])
        z=command(H/triple) if seq==(2,2) else command(H/proof,*seq)
        assert z['scope']==path and z['closed'] and all(k['closed'] for k in z['leaves']) and [k['scope'] for k in z['leaves']]==[path+[z['split']['owner'],e] for e in z['split']['spectrum']]
    ten='Continuation/F/H42EulerTenReturn.py';path=s+[p,10];z=command(H/ten);assert z['scope']==path and z['closed'] and all(k['closed'] for k in z['leaves']) and [k['scope'] for k in z['leaves']]==[path+[z['split']['owner'],e] for e in z['split']['spectrum']]
    assert 1 in d['open'];del d['owner=1'];d['open'].remove(1);d['closed']=sorted(d['closed']+[1]);d['proofs'].append('Continuation/BindH42Returns.py');return r,f
