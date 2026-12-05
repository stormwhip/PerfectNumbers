"""Deduct only x4 joint pairs whose complete extra axis closes; keep its low leaves."""
from pathlib import Path
from Verify import subtract,command
A=Path(__file__).resolve().parent/'A'


def apply(r,f):
    d=f['refined_cells']['2,6']['nested']['scopes'];a=d['2,719850697,2'];z=command(A/'X2ForbiddenSeven.py');ax,=a['partitions'];cut=z['excluded']
    assert ax['scope']==z['scope'] and ax['owner']==z['owner'] and z['absent']==z['forced']==7 and a['remaining']==ax['open'];ax['open']=a['remaining']=sorted(subtract(set(a['remaining']),cut));ax['closed']=sorted(ax['closed']+cut);ax['ban_proof']='Continuation/A/X2ForbiddenSeven.py'
    z=command(A/'X4TwelveAxis.py');j=d['2,719850697,4']['sextic_owner']['owner=2']['joint'];assert z['scope']==[2,6,2,719850697,4,23280019128724694477380389391,6,25439,2,int(j['owners'][0]),12]
    old=set(map(tuple,j['remaining']));gone=[];extra={}
    for v in z['rows']:
        e=v['scope'][-1];assert (12,e) in old and v['scope']==z['scope']+[int(j['owners'][1]),e]
        if v['closed']:gone.append((12,e));assert all(k['closed'] for k in v['leaves'])
        else:extra[str(e)]=v['split']
    j['remaining']=sorted(map(list,subtract(old,gone)));j['closed']=sorted(j['closed']+list(map(list,gone)));j['twelve_subaxes']=extra;j['twelve_proof']='Continuation/A/X4TwelveAxis.py'
    return r,f
