"""Close h14 only after the unique incumbent double-square prefix is discharged."""
from pathlib import Path
from Advance import whole
from Verify import command


def apply(r,f):
    d=f['refined_cells']['12,14'];assert d['open_paths']==[[2,2]];path=[12,14,int(d['owners'][0]),2,int(d['owners'][1]),2]
    z=command(Path(__file__).resolve().parent/'F/H14LastSquare.py');assert z['scope']==path and z['closed'] and z['split']['spectrum']==[2,4,6]
    assert [k['scope'] for k in z['leaves']]==[path+[z['split']['owner'],e] for e in z['split']['spectrum']] and all(k['closed'] for k in z['leaves'])
    whole(r,f,[12,14],'Continuation/CloseTwelveFourteen.py');return r,f
