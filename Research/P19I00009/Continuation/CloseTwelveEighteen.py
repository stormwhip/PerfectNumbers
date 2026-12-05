"""Bind all three exact surviving f12/h18 paths, not the f18 family."""
from pathlib import Path
from Verify import command
from Advance import whole


def apply(results,frontier):
    d=frontier['refined_cells']['12,18'];p=int(d['owner']);sub=d['owner=2']
    assert d['open']==[2,4,6] and sub['open']==[2]
    for e in d['open']:
        path=[12,18,p,e]+([int(sub['owner']),2] if e==2 else [])
        z=command(Path(__file__).resolve().parent/'F/H18Residual.py',e)
        assert z['scope']==path and z['closed']
        assert [x['scope'] for x in z['leaves']]==[path+[z['split']['owner'],j] for j in z['split']['spectrum']]
        assert all(x['closed'] for x in z['leaves'])
    whole(results,frontier,[12,18],'Continuation/CloseTwelveEighteen.py')
    return results,frontier
