"""Exact paid and overlap cases for one outside ordinary-emitter level."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ProbeExteriorPaid import *

if __name__=='__main__':
    if not __debug__:raise SystemExit("Assertions must be enabled") and isqrt(Z)**2!=Z and Z%2 and Z%13 and gcd(Z,q-1)==1
    # Requires earlier frozen exterior-linear projection and trillion roughness.
    R=R25+1;assert 1<12447<R
    cap,counts,last=case(33,7,R,12447)
    assert cap==537 and not last and counts=={'factor':5299,'Fermat':588,'checked overlap':9}
    print('PASS  (a,j)=(33,7), outside ordinary emitter only:',dict(counts),flush=True)
    print('PASS external-source eligible levels 74 -> 73; full unrestricted level remains open.',flush=True)
