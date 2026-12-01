"""Optional separately replayed wider roughness for paid multiplier levels 15 and 14."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import VerifyQ12Mass as V
from VerifyQ12RoughPlus import LIMITS

EXACT={15:{(2,2):(1073,65),(2,4):(3132664618243,64557423)},14:{(2,2):(5980,184),(2,4):(19730355144494,203919761)}}

if __name__=='__main__':
    if not __debug__:raise SystemExit("Assertions must be enabled")
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--level',type=int,default=15);p.add_argument('--scanner',required=True);p.add_argument('--workers',type=int,default=1);p.add_argument('--run-bound',action='store_true');d=p.parse_args();assert d.level in EXACT and 1<=d.workers<=4
    # Same arithmetic verifier, with the individually replayed stronger roughness.
    V.R25=LIMITS[d.level];V.caps[d.level]=EXACT[d.level]
    receipt=V.close(d.level,str(Path(d.scanner).resolve()),d.workers,d.run_bound)
    assert set(receipt)==set(EXACT[d.level])
    print('PASS additional q12 level',(d.level,10),'assuming separately verified roughness through',LIMITS[d.level],flush=True)
