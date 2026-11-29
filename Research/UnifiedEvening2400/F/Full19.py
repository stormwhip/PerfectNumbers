"""Cold acceptance of the (19,222) exact key, including every inherited sibling union."""
from pathlib import Path
import subprocess,sys
F=Path(__file__).resolve().parent; ROOT=F.parents[2]; RE=ROOT/'Research'; AST=RE/'AstraFinalAfternoon2400'; HIST=RE/'FinalNight2400'
CMD=[sys.executable,'-I','-S','-B','-X','int_max_str_digits=0']
def run(path,*args):
    print('REPLAY',Path(path).relative_to(ROOT),*args,flush=True)
    subprocess.run([*CMD,str(path),*args],cwd=ROOT,check=True)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('verification requires assertions')
    for name in ['Firsts','Two','Thirds','Twelve','TwentyEight','TwentyTwo','Sixteen']:run(HIST/'Root222'/(name+'.py'))
    run(HIST/'LowSeven'/'Audit222.py');run(F/'GeminiBlobs.py')
    run(AST/'Verify.py',*'forest222 forest222-stage2 root19-complete222f2 root19-222-f1g2 root19-three-more222 root19-222-f1g42 root19-f18extra222 root19-222-minor-first1 root19-finish116 root19-finish1816 root19-last222'.split())
    run(AST/'Overnight19222'/'VerifyBounds19222.py');run(F/'PartitionAudit.py')
    for row in range(1,6):run(F.parent/'B'/'Nineteen.py',str(row))
    run(F/'ForestAudit.py','1','2','3','4','5')
    print('PASS (19,222) excluded; research projection 3032/40/49/32; historical files unmodified.')
