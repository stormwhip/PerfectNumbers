"""Assemble a candidate native parent tree from all legal exact stock children."""
import json
import sys
from pathlib import Path
from Split import SPLITS, REPLAY
from Scope import HERE, V, cases

W=HERE/'Work'
pool=json.loads((W/'HistoricalRegistry.json').read_bytes())
reg,_=REPLAY['registries'](pool)
assert REPLAY['replay_bans']()['whole_h6_forbids']==5
name,*tags=sys.argv[1:]
_,s,d=next(row for row in cases() if row[0]==name)
seed=REPLAY['local_seed'](s)
B,st=V._seed(seed,reg)
p=SPLITS[name]
body=['V22CERT1',f'split {p}']
missing=[]
for state in V._split(st,V._arithmetic(st),p,B):
    a=V._arithmetic(state)
    if a.conflict:body.append('conflict');continue
    if a.x*a.d>B:body.append('size');continue
    if a.sigma>2*a.x:body.append('over');continue
    e=dict(state.exact)[p]
    ss=seed+f'exact {p} {e}\n'
    assert V._seed(ss,reg)[1]==state
    options=[]
    for tag in tags:
        fi=W/f'{name}D{e}.{tag}.v22'
        if fi.exists():
            text=fi.read_text()
            if 'open' not in text.splitlines():options.append(text)
    for text in sorted(options,key=len):
        try:r=V.verify_summary(ss,text,registry=reg,depth_limit=255-d,collect_open=False)
        except ValueError:continue
        if not r.proved:continue
        body.extend(text.splitlines()[1:]);break
    else:missing.append(e);body.append('open')
assert not missing, missing
full='\n'.join(body)+'\n'
r=V.verify_summary(seed,full,registry=reg,depth_limit=256-d,collect_open=False)
assert r.proved and r.open_leaves==0
(W/f'{name}.graft.v22').write_text(full,encoding='ascii',newline='\n')
print(name,r.closed_leaves,r.open_leaves,flush=True)
