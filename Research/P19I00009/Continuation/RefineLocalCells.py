"""Attach post-closure conditional exclusions, preserving all other scopes."""
from pathlib import Path
from Verify import command,subtract
F=Path(__file__).resolve().parent/'F'


def apply(results,frontier):
    cells=frontier['refined_cells'];h=cells['12,14']
    for path in [[2,1,2],[6],[10]]:
        z=command(F/'H14Remaining.py',*path)
        assert z['scope']==[12,14,*[a for p,e in zip(h['owners'],path) for a in (int(p),e)]]
        assert z['closed'] and all(k['closed'] for k in z['leaves']);h['open_paths'].remove(path)
        h.setdefault('closed_paths',[]).append(path)
    h['proofs'].append('Continuation/F/H14Remaining.py')
    h=cells['12,30'];orig=h['live_scopes'][:];assert len(orig)==9
    for i in [3,6,8]:
        z=command(F/'H30Residual.py',i);assert z['scope']==orig[i] and z['closed']
        assert all(k['closed'] for k in z['leaves']);h['live_scopes'].remove(z['scope'])
    h['proofs'].append('Continuation/F/H30Residual.py')
    for k in [2,4,6,40]:
        key=f'12,{k}';assert k in frontier['seconds_remaining']['12'] and key not in cells
        z=command(F/'LowCellAxes.py',k);p=z['split']['owner'];scope=[12,k];assert z['scope']==scope
        assert z['remaining']==sorted(subtract(set(z['split']['spectrum']),z['excluded']))
        assert [x['scope'] for x in z['leaves']]==[scope+[p,e] for e in z['excluded']] and all(x['closed'] for x in z['leaves'])
        cells[key]=dict(coordinate='forced_owner_exponent',owner=str(p),scope=scope,prior=z['split']['spectrum'],
                        closed=z['excluded'],open=z['remaining'],tail=z['split']['first_unaffordable'],proof='Continuation/F/LowCellAxes.py')
    return results,frontier
