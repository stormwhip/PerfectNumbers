"""Close the second cell only after composing both exact primary branches."""
from pathlib import Path
from Advance import whole
from Verify import command

HERE=Path(__file__).resolve().parent


def apply(results,frontier):
    parent=frontier['refined_cells']['12,28']
    assert parent['open']==[2] and parent['closed']==[1,4,5,6]
    assert parent['owner=1']['open']==[]
    p=int(parent['owner']); q=int(parent['owner=1']['owner'])
    axis=command(HERE/'F/H28SquareAxis.py')
    assert axis['scope']==[12,28,p,2] and axis['split']['owner']==q
    assert axis['remaining']==[2] and sorted([2]+axis['excluded'])==axis['split']['spectrum']
    assert [x['scope'] for x in axis['leaves']]==[axis['scope']+[q,e] for e in axis['excluded']]
    assert all(x['closed'] for x in axis['leaves'])
    last=command(HERE/'F/H28DoubleSquare.py')
    assert last['scope']==axis['scope']+[q,2] and last['closed']
    assert [x['scope'] for x in last['leaves']]==[last['scope']+[last['split']['owner'],e] for e in last['split']['spectrum']]
    assert all(x['closed'] for x in last['leaves'])
    whole(results,frontier,[12,28],'Continuation/CloseTwentyEight.py')
    return results,frontier
