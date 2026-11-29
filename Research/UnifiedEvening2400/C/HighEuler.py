"""Position-to-exclusion transfer on the exact root 31 prefix."""
import json,sys
from pathlib import Path
base=Path(__file__).parent
F=json.loads((base/'Tables.json').read_text())
if '--subcube' in sys.argv:
    rows=json.loads((base/'SubCube.json').read_text()); F={k:{'frontier':r['front']} for k,r in zip(('A','C'),rows)}
amin=F['A']['frontier'][0][1]
A=(31**269-1)//30//3229; C=(3229**103-1)//3228; X=31**268*3229**102; L=X*A*C; B=10**2400
counts=[0,0,0]; novel=[0,0,0]; left=[[],[],[]]
for i in range(269):
 for j in range(102):
    m=31**i*3229**j; Q=2*m-1; category=(0 if i*j else 1 if i else 2)
    if not (i or j>=amin):continue # reciprocity or table A
    if not (j>=28 or any(i>=u and j>=v for u,v in F['C']['frontier'])):continue
    # alpha>=9 is separate from exact five, reducing price uniformly as needed.
    if i*j:
        # q^(2alpha-10) >= (alpha+1) for alpha>=9, and alpha=5 gives V=1.
        over=L*Q**10>2*B*m
    else:
        # sigma(q^5) factorization; zero coordinate divides at most one quadratic.
        over=(L*Q**9>B and L*Q**10>2*B*m*(Q*Q+Q+1))
    if over:
        counts[category]+=1; novel[category]+=int(m<10**(128 if i*j else 179))
    else:left[category].append([i,j])
print(json.dumps(dict(closed_high=counts,below_previous_multiplier_threshold=novel,exterior_not_closed=left)))
