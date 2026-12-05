"""Exact difference against the four open h26 primary heights."""
from pathlib import Path
from Advance import whole
from Verify import command

F=Path(__file__).resolve().parent/'F'


def apply(results,frontier):
    parent=frontier['refined_cells']['12,26'];p=int(parent['owner'])
    assert parent['open']==[2,6,8,18]
    primary=command(F/'H26Common.py')
    def covers(z,path):
        assert z['scope']==path and z['closed']
        ax=z['split'];assert ax['first_unaffordable']>max(ax['spectrum'])
        assert [w['scope'] for w in z['leaves']]==[path+[ax['owner'],e] for e in ax['spectrum']]
        assert all(w['closed'] for w in z['leaves'])
    covers(primary,[12,26,p,2])
    for e,name,es in [(6,'six',[2]),(8,'eight',[2,4]),(18,'eighteen',[2,4])]:
        sub=parent[f'owner={e}'];path=[12,26,p,e]
        assert sub['scope']==path and sub['open']==es
        for j in es:covers(command(F/'H26LowerAxes.py',name+str(j)),path+[int(sub['owner']),j])
    whole(results,frontier,[12,26],'Continuation/CloseTwentySix.py')
    return results,frontier
