"""Exact disjoint/overlap multiplier test for the next exterior-only branch."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ProbeExteriorPaid import *

if __name__=='__main__':
    if not __debug__:raise SystemExit("Assertions must be enabled") and isqrt(Z)**2!=Z and R25==1023003350461
    R=R25+1;cap,counts,last=case(32,7,R,236505)
    assert cap==3824 and not last and counts=={'factor':100548,'Fermat':11270,'checked overlap':211}
    print('PASS q12 outside ordinary emitter only (32,7)',dict(counts),flush=True)
    print('PASS exterior-only 73 → 72 given prior proofs; no additional full level.',flush=True)
