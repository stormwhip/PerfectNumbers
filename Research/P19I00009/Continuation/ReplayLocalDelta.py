"""Replay only the post-b554392f delta, starting from the two exact Git blobs.

This incremental check does not replace the full continuation/archival replay.
"""
from pathlib import Path
import subprocess,json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H28EulerCut,CloseTwentyEight,CloseTwentySix,CloseSixtySix,CloseOriginalTwenty,CloseTwelveEighteen,CloseTwelveSixteen,RefineLocalCells
import OriginalCuts,CloseOriginalSix
from Verify import json_shape

BASE='b554392f5a849820cd2550aa994010d2b9e6fd72'
STAGES=(H28EulerCut,CloseTwentyEight,CloseTwentySix,CloseSixtySix,CloseOriginalTwenty,CloseTwelveEighteen,CloseTwelveSixteen,RefineLocalCells,OriginalCuts,CloseOriginalSix)


def replay():
    assert __debug__
    root=HERE.parents[2];directory=HERE.parent.relative_to(root).as_posix()
    def baseline(n):return json.loads(subprocess.check_output(['git','show',f'{BASE}:{directory}/{n}'],cwd=root))
    r,f=baseline('Results.json'),baseline('LocalFrontier.json')
    assert f['key']==[19,30] and f['shard']=='P19_I00009'
    assert sum(map(len,f['seconds_remaining'].values()))==18 and len(f['h6_triples_remaining'])==6
    for stage in STAGES:r,f=stage.apply(r,f)
    for n,z in [('Results.json',r),('LocalFrontier.json',f)]:assert json_shape(z)==json.loads((HERE.parent/n).read_bytes()),n
    return dict(base=BASE,stages=[m.__name__ for m in STAGES],remaining=f['seconds_remaining'],h6=f['h6_triples_remaining'],status=r['status'])


if __name__=='__main__':print(json.dumps(replay()))
