"""Replay only the post-b554392f delta, starting from the two exact Git blobs.

This incremental check does not replace the full continuation/archival replay.
"""
from pathlib import Path
import subprocess,json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H28EulerCut,CloseTwentyEight,CloseTwentySix,CloseSixtySix,CloseOriginalTwenty,CloseTwelveEighteen,CloseTwelveSixteen,RefineLocalCells
import OriginalCuts,CloseOriginalSix,RefineEulerAndUpper,CloseTwelveFourteen,OriginalSecondCut,RefineFortyTwoEuler,RefineFixedEuler,BindH42Lower,BindH42Six
from Verify import json_shape

BASE='b554392f5a849820cd2550aa994010d2b9e6fd72'
STAGES=(H28EulerCut,CloseTwentyEight,CloseTwentySix,CloseSixtySix,CloseOriginalTwenty,CloseTwelveEighteen,CloseTwelveSixteen,RefineLocalCells,OriginalCuts,CloseOriginalSix,RefineEulerAndUpper,CloseTwelveFourteen,OriginalSecondCut,RefineFortyTwoEuler,RefineFixedEuler,BindH42Lower,BindH42Six)


CHECKPOINT='a55b0f3af90404bc8afa12dd11527f662db66445'


def replay(expected_commit=None,from_checkpoint=False):
    assert __debug__
    root=HERE.parents[2];directory=HERE.parent.relative_to(root).as_posix()
    def baseline(n):return json.loads(subprocess.check_output(['git','show',f'{BASE}:{directory}/{n}'],cwd=root))
    r,f=baseline('Results.json'),baseline('LocalFrontier.json')
    assert f['key']==[19,30] and f['shard']=='P19_I00009'
    assert sum(map(len,f['seconds_remaining'].values()))==18 and len(f['h6_triples_remaining'])==6
    stages=STAGES
    if from_checkpoint:
        def snap(n):return json.loads(subprocess.check_output(['git','show',f'{CHECKPOINT}:{directory}/{n}'],cwd=root))
        r,f=snap('Results.json'),snap('LocalFrontier.json');assert f['key']==[19,30] and sum(map(len,f['seconds_remaining'].values()))==13 and len(f['h6_triples_remaining'])==4
        stages=STAGES[STAGES.index(CloseOriginalSix)+1:]
    for stage in stages:r,f=stage.apply(r,f)
    for n,z in [('Results.json',r),('LocalFrontier.json',f)]:
        raw=(HERE.parent/n).read_bytes() if expected_commit is None else subprocess.check_output(['git','show',f'{expected_commit}:{directory}/{n}'],cwd=root)
        assert json_shape(z)==json.loads(raw),n
    return dict(base=CHECKPOINT if from_checkpoint else BASE,stages=[m.__name__ for m in stages],remaining=f['seconds_remaining'],h6=f['h6_triples_remaining'],status=r['status'])


if __name__=='__main__':
    # Freeze the expected documents when explicitly requested (long-running checks).
    import argparse
    cli=argparse.ArgumentParser(description=__doc__);cli.add_argument('--expected-commit')
    cli.add_argument('--from-checkpoint',action='store_true',help='replay the suffix after a55b0f3a; does not check the prefix')
    args=cli.parse_args();print(json.dumps(replay(args.expected_commit,args.from_checkpoint)))
