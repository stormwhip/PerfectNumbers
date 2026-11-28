import json,sys
from pathlib import Path
sys.path.insert(0,'Research/AstraFinalAfternoon2400/OvernightAudit')
import audit7x34_lib as L
W=Path('Research/AstraFinalAfternoon2400/Overnight7ThirtyFour/Work/certs')
for name in ('78','72','66','60'):
    p=W/(name+'.json')
    if not p.exists(): continue
    d=json.load(open(p)); f=d['f']; rows=((7,34),(L.T,f))
    live,X,D,n=L.exact_state(rows,L.BANS); s=L.State(rows)
    roots=d['roots']; owners=[tuple(x) for x in d['owners']]; head=d['head']
    bad_roots=[r for r in roots if D%r]
    bad_owner=[(q,z) for q,z in owners if D%q==0]
    par=dict(owners)
    # single parent + reachability (structure only)
    kids={q:[] for q in set(roots)|set(par)|set(par.values())}
    for q,z in owners: kids.setdefault(z,[]).append(q)
    seen=set();stack=list(roots);dup=False
    while stack:
        z=stack.pop()
        if z in seen: dup=True;break
        seen.add(z);stack.extend(kids.get(z,[]))
    print(f,'legal',live,'roots',len(roots),'owners',len(owners),'head',head,
          'bad_roots',len(bad_roots),'bad_owner',len(bad_owner),
          'single_parent',len(par)==len(owners),'reach_all',seen==set(par)|set(roots),'dup',dup)
