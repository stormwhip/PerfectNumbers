"""Glue exact subtree cuts to the five survivors, never deducting a whole triple."""
from pathlib import Path
from Verify import command,subtract
A=Path(__file__).resolve().parent/'A'


def apply(results,frontier):
    cell=frontier['refined_cells']['2,6'];scopes=cell['nested']['scopes'];orig=set(map(tuple,frontier['h6_triples_remaining']))
    for a,x in [(2,2),(2,28),(22,2)]:
        t=(a,719850697 if a==2 else 47,x);assert t in orig;key=','.join(map(str,t));s=[2,6,*t]
        z=command(A/'H6RootAxisCuts.py',a,x);assert z['scope']==s
        ax=z['split'];p=ax['owner'];cut=z['excluded']
        assert [w['scope'] for w in z['leaves']]==[s+[p,e] for e in cut] and all(w['closed'] for w in z['leaves'])
        if a==22:
            d=scopes[key];v,=d['partitions'];assert v['owner']==p and v['scope']==s and v['open']==d['remaining']
            d['remaining']=v['open']=sorted(subtract(set(d['remaining']),cut));v['additional_closed']=cut
        else:
            assert key not in scopes
            live=sorted(subtract(set(ax['spectrum']),cut));v=dict(scope=s,owner=p,live=ax['spectrum'],open=live,closed=cut,tail=ax['first_unaffordable'])
            scopes[key]=dict(partitions=[v],remaining=live)
        scopes[key]['last_axis_proof']='Continuation/A/H6RootAxisCuts.py'
    t=(2,719850697,6);assert t in orig
    z=command(A/'X6Residual.py');assert z['scope']==[2,6,*t] and not z['closed'] and len(z['remaining'])==6
    assert all(w['closed'] for w in z['leaves']) and len(set(map(tuple,z['remaining'])))==6
    scopes['2,719850697,6']=dict(live_scopes=z['remaining'],axes=z['axes'],proof='Continuation/A/X6Residual.py')
    z=command(A/'X4JointPrices.py');d=scopes['2,719850697,4'];sub=d['sextic_owner']['owner=2'];j=sub['joint']
    assert z['scope']==[2,6,2,719850697,4,23280019128724694477380389391,6,25439,2]
    assert z['owners']==list(map(int,j['owners'])) and d['remaining']==[6] and d['sextic_owner']['open']==[2]
    p,q=z['owners'];assert [w['scope'] for w in z['leaves']]==[z['scope']+[p,a,q,b] for a,b in z['excluded']]
    assert all(w['closed'] for w in z['leaves'])
    cut=list(map(tuple,z['excluded']));j['remaining']=sorted(map(list,subtract(set(map(tuple,j['remaining'])),cut)))
    j['closed']=sorted(j['closed']+z['excluded']);j['last_proof']='Continuation/A/X4JointPrices.py'
    return results,frontier
