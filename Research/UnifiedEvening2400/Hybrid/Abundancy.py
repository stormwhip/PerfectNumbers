"""Derive strict abundance cuts/forbidden small primes using necessary support only."""
from fractions import Fraction
from math import prod,isqrt
from pathlib import Path
import sys,json
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H.parent));import PivotPrice as P

def minimum(rows,roots,add=None):
    fixed=dict(rows);A=prod(P.G(q,h) for q,h in rows);X=prod(q**h for q,h in rows);S=A//(A&-A);C={r:P.vp(S,r) for r in roots};
    if add is not None and add not in fixed:C[add]=max(1,C.get(add,0))
    vals=[];I=lambda r,h:Fraction(P.G(r,h),r**h)
    for q in [None]+([] if any(h%2 for h in fixed.values()) else [r for r in C if r%4==1]):
        vals.append(Fraction(A,X)*prod(I(r,a+((1-a)%4 if q==r else a%2)) for r,a in C.items()))
    return min(vals)

def bans(tr):
    rows=tr['rows'];roots=tr['roots'];assert all(P.vp(prod(P.G(z,e) for z,e in rows),r)>0 for r in roots);v=minimum(rows,roots)
    if v>2:return None
    # upper tail for a new prime only weakens conditional absence info; no
    # use of 'not in this list' as existence or as an excluded prime.
    return [r for r in range(3,300,2) if all(r%d for d in range(2,isqrt(r)+1)) and r not in dict(rows) and r not in roots and minimum(rows,roots,r)>2]
if __name__=='__main__':
    p=H/'Partitions';print([(f.name,bans(json.loads(f.read_bytes()))) for f in p.glob('whole*.json') if json.loads(f.read_bytes())['floor']<2401])
