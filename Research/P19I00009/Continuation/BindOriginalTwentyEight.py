"""Exclude a whole original x28 triple, never the whole (2,6) cell."""
from pathlib import Path
from Verify import command,subtract


def apply(r,f):
    t=(2,719850697,28);key=','.join(map(str,t));s=[2,6,*t];sc=f['refined_cells']['2,6']['nested']['scopes'];a=sc[key];b,=a['partitions'];proof='Continuation/A/R6Original28.py';z=command(Path(__file__).resolve().parent.parent/proof)
    assert z['scope']==b['scope']==s and z['owner']==b['owner'] and z['new_closed']==a['remaining']==b['open'] and z['old_closed']==b['closed'] and z['square_leaves']==115 and z['closed'] and not z['remaining'] and z['new_original_exclusions']==[list(t)]
    assert 6 in f['seconds_remaining']['2'];f['h6_triples_remaining']=sorted(map(list,subtract(set(map(tuple,f['h6_triples_remaining'])),[t])));del sc[key]
    assert t not in set(map(tuple,r['whole_h6_triples_closed']));r['whole_h6_triples_closed']=sorted(r['whole_h6_triples_closed']+[list(t)]);r['whole_h6_triple_proofs'][key]=proof;return r,f
