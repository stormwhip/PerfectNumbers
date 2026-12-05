"""Bind the independent all-role proof to the last free exterior scope."""
from pathlib import Path
from Advance import whole
from Verify import command


def apply(results,frontier):
    d=frontier['refined_cells']['12,66'];s=d['owner=2'];last=s['owner=2']
    assert d['open']==s['open']==[2] and last['open']==['free_exterior']
    z=command(Path(__file__).resolve().parent/'F/H66FreeAxis.py')
    path=[12,66,int(d['owner']),2,int(s['owner']),2]
    assert z['scope']==path and z['closed']
    assert [x['scope'] for x in z['leaves']]==[path+[z['split']['owner'],e] for e in z['split']['spectrum']]
    assert all(x['closed'] for x in z['leaves'])
    whole(results,frontier,[12,66],'Continuation/CloseSixtySix.py')
    return results,frontier
