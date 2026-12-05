"""Check the complete remaining six paths before removing the original x6 triple."""
from pathlib import Path
from Verify import command,subtract


def apply(results,frontier):
    cell=frontier['refined_cells']['2,6'];scopes=cell['nested']['scopes'];key='2,719850697,6';t=(2,719850697,6)
    live=scopes[key]['live_scopes'];assert len(live)==6
    proof='Continuation/A/X6LastAxes.py';script=Path(__file__).resolve().parent.parent/proof
    for path in live:
        assert path[:5]==[2,6,*t];z=command(script,*path[6::2]);assert z['scope']==path and z['closed']
        assert [v['scope'] for v in z['leaves']]==[path+[z['split']['owner'],e] for e in z['split']['spectrum']]
        assert all(v['closed'] for v in z['leaves'])
    del scopes[key]
    frontier['h6_triples_remaining']=sorted(map(list,subtract(set(map(tuple,frontier['h6_triples_remaining'])),[t])))
    done=set(map(tuple,results['whole_h6_triples_closed']));assert t not in done
    results['whole_h6_triples_closed']=sorted(map(list,done|{t}));results['whole_h6_triple_proofs'][key]='Continuation/CloseOriginalSix.py'
    return results,frontier
