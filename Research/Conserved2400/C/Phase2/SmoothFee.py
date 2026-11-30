"""Premium of the compulsory anonymous root A=(7^487−1)/(6st) after excising the true Euler. Bounds use actual odd-row base-order and component length, not an assumption of prime cofactor."""
from pathlib import Path
import sys,json
from math import gcd,prod,isqrt
from functools import cache
sys.path.insert(0,str(Path(__file__).resolve().parent));from Support import *
A=(7**487-1)//(6*s*t)
@cache
def valmax(l):
 # Every unknown prime r|A has ord_r(7)=487 and r≡1 mod 974. For an odd ordinary geometric row r^e, 7 supply can originate via order 1,3. Need a universal ceiling for quantities where r^e/mrow² < r^(v_r(A)). Key: all small-exponent r (CRT cubic supply) included in global table iff r^2 <mrow^2, but r^2 may pass price only by too small a margin for the A charge. Verify via local order tests mod the FACTORED known targets, without pretending to know r|A.
 return None

def premium_rough(st,roots,threshold=10**7):
 # Basic coupon for a forced true ordinary anonymous prime factor, with no claim of multiplying A into the price. If the target orders are non-weight-bearing at r, it pays its full input. A gcd with union of cyclotomic residues is not feasible; this is a scaffold for exact small exponent exception exclusion.
 for x in roots:assert st.D%x==0
 return 1
