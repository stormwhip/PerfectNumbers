"""Export exact anchor2/x12 residual seeds and authenticated known owners."""
import json
from pathlib import Path
import runpy
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Scope import HERE,V,seed,packet
H=runpy.run_path(str(HERE/'Hybrid2x12.py'))
R=H['REPLAY']
T=H['T']
P=H['SPLITS']['KGe2x12']
assert __debug__ and R['replay_bans']()['whole_h6_forbids']==5
pool=packet(H['PARTIAL'])['ecpp']; pool.update(packet(H['P'])['ecpp']);pool.update(packet(HERE/'Hybrid22Chains.json.gz')['ecpp'])
# The x12 terminal's extra 45-digit certificate is carried by a small independent registry.
extra=HERE/'TerminalOwnerChains.json.gz'
if extra.exists():pool.update(packet(extra)['ecpp'])
reg,_=R['registries'](pool)
rows=[]
for e in (1,2):
    z,_,h=H['RULES'][e]
    s=R['local_seed'](seed(2,12))+f'exact {P} {e}\nexact {z} 2\n'
    b,st=V._seed(s,reg);ar=V._arithmetic(st);cap=b//ar.x
    candidates={*h,3,13,19,23,37,43,73,89,97,181,277,499,911,15901,38167,38239,44587,418699}
    if e==1:candidates.add(220565994268871118344609162830998722511425551)
    owners=[]
    for p in sorted(candidates):
        if ar.d%p==0 and reg(p):owners.append([p,V._vp(ar.d,p)[0]])
    gaps=[[p,ex-V._vp(ar.sigma,p)[0]] for p,ex in st.exact if ex>V._vp(ar.sigma,p)[0]]
    rows.append(dict(first_split=e,second_split_prime=z,second_split_exponent=2,seed=s,
                     exact=list(st.exact),local_bans=sorted(st.ban),euler_fixed=bool(st.euler),
                     X=ar.x,sigma=ar.sigma,D=ar.d,budget=b,cap=cap,ext=cap//ar.d,
                     exact_gaps=gaps,known_owners=owners))
print(json.dumps({'original_triple':[2,719850697,12],'branches':rows},indent=2))
