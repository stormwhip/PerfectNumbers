"""Deduct exactly the anchor-2/x20 original triple."""
from pathlib import Path
from Verify import command,subtract


def apply(results,frontier):
    path='Continuation/A/H6ProductAxes.py';z=command(Path(__file__).resolve().parent.parent/path)
    t=(2,719850697,20);scope=[2,6,*t]
    assert z['scope']==scope and z['closed'] and 6 in frontier['seconds_remaining']['2']
    assert [x['scope'] for x in z['leaves']]==[scope+[z['split']['owner'],e] for e in z['split']['spectrum']]
    assert all(x['closed'] for x in z['leaves'])
    frontier['h6_triples_remaining']=sorted(map(list,subtract(set(map(tuple,frontier['h6_triples_remaining'])),[t])))
    done=set(map(tuple,results['whole_h6_triples_closed']));assert t not in done
    results['whole_h6_triples_closed']=sorted(map(list,done|{t}))
    results['whole_h6_triple_proofs'][','.join(map(str,t))]=path
    return results,frontier
