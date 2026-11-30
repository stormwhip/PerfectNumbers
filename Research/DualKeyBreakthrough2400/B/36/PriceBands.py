"""A block-overlap price via exclusion of a bounded fractional excess: permit exceptionally tiny internal sources by charging the *entire block*, not each depth independently."""
import sys,json,gzip
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from Reserve256 import *
sys.path.insert(0,str(R/'UnifiedEvening2400/Lattice/SmallKeys'));import Powers

def run(f,slack,gen):
    # If c=1 and h>=2 reserve 1/f of c; if c>=2 reserve c/f. All at a single fraction. For a deficient internal row accept a bounded per-prime loss max(1,p^{2u}/r^{h-c/f}); charge a GLOBAL budget of lost D-fraction only for the small-size portion.
    # Instead of huge basis at low supply depth, allow global collateral shortfall by granting log(p^j)/R. This routine scopes a source class by c=1 vs c>=2, with exact full upper bound for all discounted rows via an independent product over real source prime divisors of D.
    # Per-atom global shortfall is handled by proving the full stronger f only at depths above cutoff; then treating low depth roots by an additive integer budget, via maximum number of possible such prime factors in D.
    raise NotImplementedError('Discovery only; no partial certificate from this route')
