"""Remove precisely the three incumbent (12,16) prefixes."""
from pathlib import Path
from Advance import whole
from Verify import command


def apply(results,frontier):
    d=frontier['refined_cells']['12,16'];assert d['open_paths']==[[2,1,2],[2,2],[4]]
    for heights,case in zip(d['open_paths'],('fixed','square','four')):
        z=command(Path(__file__).resolve().parent/'F/H16Residual.py',case)
        path=[12,16,*[v for p,e in zip(d['owners'],heights) for v in (int(p),e)]]
        assert z['scope']==path and z['closed']
        assert [x['scope'] for x in z['leaves']]==[path+[z['split']['owner'],j] for j in z['split']['spectrum']]
        assert all(x['closed'] for x in z['leaves'])
    whole(results,frontier,[12,16],'Continuation/CloseTwelveSixteen.py')
    return results,frontier
