"""Deduct only the verified heights after the primary Euler elimination."""
from pathlib import Path
from Verify import command,subtract


def apply(r,f):
    d=f['refined_cells']['12,42'];assert d['open']==[2,10] and 'owner=2' not in d
    proof='Continuation/F/H42SquareUpper.py';z=command(Path(__file__).resolve().parent.parent/proof);s=[12,42,int(d['owner']),2];ax=z['split'];q=ax['owner'];cut=z['closed']
    assert z['scope']==s and [c['scope'] for c in z['leaves']]==[s+[q,e] for e in cut] and all(c['closed'] for c in z['leaves'])
    remain=sorted(subtract(set(ax['spectrum']),cut));assert remain==z['remaining'];d['owner=2']=dict(owner=str(q),open=remain,closed=cut,tail=ax['first_unaffordable'],proofs=[proof]);return r,f
