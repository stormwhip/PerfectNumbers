"""Bind new h70 cuts to the exact mandatory-owner cover, optionally cold-replay history."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from Roles import T,S,screen
from Scope import BASE,E,H70,HIST,O,domain,h70_rows,registry,seed
from H70Lower import SPLIT
from Low70 import Q as LOW, prepare as prepare_low, run as run_low
from Carrier import run as run_carrier


def invoke(path,*options):
    p=subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(path),*options],
                     check=True,text=True,capture_output=True,timeout=600)
    return [json.loads(line) for line in p.stdout.splitlines()]


def add(verified,whole,ls):
    ls=tuple(ls)
    assert len(set(ls))==len(ls) and set(ls)<=whole and not set(ls)&verified
    verified.update(ls)


def run(history=False):
    assert __debug__ and 70 in domain()
    O.owner_registry=registry
    P=BASE[1];root=seed(70)
    whole=set(E.split(root,P));assert len(whole)==23
    hist=json.loads((HIST/'Packets/H70Owners.json').read_bytes())
    assert hist['h']==70 and hist['owner']==P and hist['exact_spectrum']==sorted(whole)
    already=set();add(already,whole,hist['closed']);add(already,whole,(14,16,6,8))
    assert whole-already=={2,4,10,12}
    lower=json.loads((HIST/'Packets/H70Lower.json').read_bytes())
    for a,q in SPLIT.items():
        row={**root,P:a}; _,_,D=E.state(row)
        assert registry()(q) and D%q==0
        spec=set(E.split(row,q)); assert sorted(spec)==lower[str(a)]['spectrum']
        historical=set(); add(historical,spec,lower[str(a)]['closed'])
        if a==12:add(historical,spec,(12,14))
        assert spec-historical==set(H70[a])
    got={a:[] for a in H70}
    for (a,b),rows in h70_rows():
        z=screen(rows,(T,S,P)); assert z['closed'], (a,b,z)
        print(json.dumps(dict(scope=[12,70,P,a,SPLIT[a],b],**z),sort_keys=True),flush=True)
        got[a].append(b)
    assert {a:tuple(es) for a,es in got.items()}==H70
    rows,q,es=prepare_low(4)
    assert rows=={**root,P:4} and q==LOW[4]
    covered=[]
    for z in run_low(4,es):
        assert z['closed'] and z['scope'][:-1]==[12,70,P,4,q]
        covered.append(z['scope'][-1]); print(json.dumps(z,sort_keys=True),flush=True)
    assert covered==es
    rows,q,es=prepare_low(2)
    assert rows=={**root,P:2} and q==LOW[2] and es==list(range(2,33,2))
    p2closed=set()
    for z in run_low(2,es[4:]):
        assert z['closed'] and z['scope'][:-1]==[12,70,P,2,q]
        add(p2closed,set(es),(z['scope'][-1],));print(json.dumps(z,sort_keys=True),flush=True)
    free_bound=None
    for e in (4,6,8,2):
        z,windows=run_carrier(e)
        assert z['scope']==[12,70,P,2,q,e] and not (z['named'] or z['internal'])
        assert all(c['complete'] and not c['open'] for c in z['carriers'])
        print(json.dumps(z,sort_keys=True),flush=True)
        if e!=2:
            assert z['closed'] and not windows
            add(p2closed,set(es),(e,))
        else:
            assert not z['closed'] and len(windows)==z['free']==406 and z['free_coordinates']==48
            free_bound,remaining=run_carrier(e,targets='both',project_only=True)
            assert free_bound['scope']==z['scope'] and free_bound['targets']==(T,S,P,q)
            assert free_bound['gaps']==[11,69,1,1] and not (remaining or free_bound['free'] or free_bound['free_coordinates'])
            assert free_bound['free_div']==237 and free_bound['qcuts']==2
            print(json.dumps(dict(four_target_free=free_bound),sort_keys=True),flush=True)
            add(p2closed,set(es),(e,))
    assert set(es)==p2closed and free_bound is not None
    if history:
        d=invoke(HIST/'Check70.py')[-1]; assert d['h']==70 and d['owner']==P and d['closed']==hist['closed']
        a=invoke(HIST/'H70Even.py','--check','14','16');assert [p['height'] for p in a]==[14,16] and all(p['closed'] for p in a)
        a=invoke(HIST.parent/'F/H70V68.py','8','6','--check');assert [p['scope'] for p in a]==[[12,70,P,8],[12,70,P,6]] and all(p['closed'] for p in a)
        d=invoke(HIST/'H70Lower.py','--replay')[-1]
        assert d=={'10':{'owner':SPLIT[10],'open':list(H70[10])},'12':{'owner':SPLIT[12],'open':[*H70[12],12,14]}}
        h=invoke(HIST/'H70Child14.py','--check')[-1]; assert h['closed'] and h['height']==12 and h['exact']==[SPLIT[12],14]
        h=invoke(HIST/'H70Child12Roles.py')[-1]; assert h['closed'] and h['scope']==[12,70,P,12,SPLIT[12],12]
    new={2,4,10,12};assert whole-already==new
    return dict(scope=[12,70],history_replayed=history,primary_owner=P,new_secondary=got,
                primary_four_secondary=covered,primary_closed=sorted(new),
                primary_two_secondary_closed=sorted(p2closed),
                primary_remaining=sorted(whole-already-new),closed=history)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cold-history',action='store_true',help='also replay all historical h70 cuts')
    p.add_argument('--check',action='store_true',help='require cold whole-cell closure')
    a=p.parse_args()
    receipt=run(a.cold_history)
    if a.check:assert receipt['closed'] and not receipt['primary_remaining']
    print(json.dumps(receipt,sort_keys=True),flush=True)
