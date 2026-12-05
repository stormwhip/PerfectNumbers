"""Remove the exact h42 primary-six branch after its ten remaining children."""
from pathlib import Path
from Verify import command,subtract


def apply(r,f):
    a=f['refined_cells']['12,42'];b=a['owner=6'];proof='Continuation/F/H42OrdSixFinal.py';z=command(Path(__file__).resolve().parent.parent/proof)
    assert z['scope']==[12,42,int(a['owner']),6] and z['split']['owner']==int(b['owner']) and z['closed'] and z['domain']==b['open']
    assert set(z['domain'])|set(b['closed'])==set(z['split']['spectrum']) and not set(z['domain'])&set(b['closed'])
    assert [w['scope'] for w in z['leaves']]==[z['scope']+[int(b['owner']),e] for e in z['domain']] and all(w['closed'] for w in z['leaves'])
    a['open']=sorted(subtract(set(a['open']),[6]));a['closed']=sorted(a['closed']+[6]);del a['owner=6'];a['proofs'].append(proof);return r,f
