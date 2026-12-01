"""Exact external-source-only q^12 exclusion by finite Euler-prime sieve."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Q12ExternalPaid import *

if __name__=='__main__':
    if not __debug__:raise SystemExit("Assertions must be enabled") and isqrt(Z)**2!=Z
    R=R25+1
    for a,u,v in ((36,1,1),(35,34,16),(34,655,311)):
        assert ecap(a,7,R)==u
        t,k=exact_t(a,7,u,R);assert not t and k=={'Fermat':v}
        print('PASS q12 exterior ordinary source only',a,7,'cap',u,'proved composite',v,flush=True)
    b={(a,j) for j in (6,7) for a in range(7 if j==6 else 0,47) if not ext(a,j,R)}
    assert b=={(a,6) for a in range(7,47)}|{(a,7) for a in range(37)}
    assert len(b-{(34,7),(35,7),(36,7)})==74
    print('PASS external ordinary-source eligibility only: 77 -> 74; no new unconditional q12 exclusion.',flush=True)
