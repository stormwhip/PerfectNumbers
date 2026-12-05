"""Replay the cold h30 scoped frontier; no whole h30 exclusion is claimed."""
from argparse import ArgumentParser
from pathlib import Path
import json, subprocess, sys

HERE=Path(__file__).resolve().parent
STAGES=('Part30High','Part30More','Cut30A10','Cut30A8','Part30A4','Close30A4',
        'Part30A1','Cut30A1P4','Part30A1J','Part30A6','Close30A6',
        'Part30A2','Part30A2Low','Part30A12','Part30A12More','Cut30A12P1')


def load(name,replay):
    receipt=json.loads((HERE/(name+'Receipt.json')).read_bytes())
    if replay:
        x=subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(HERE/(name+'.py')),'--check'],
                         stdout=subprocess.PIPE,check=True,text=True)
        assert json.loads(x.stdout.rstrip().splitlines()[-1])==receipt,name
    return receipt


def compose(replay):
    assert __debug__
    v={n:load(n,replay) for n in STAGES}
    stage=tuple(v.values());a=8991439855519813;p=854308671269;s=[12,30];r=[*s,a]
    for n,z in v.items():
        assert z['whole_closed'] is False and z['scope'][:2]==s
        if len(z['scope'])>2:assert z['scope'][2]==a
        if 'prior_required' in z:
            assert z['prior_required'].endswith('.py --check')
            assert z['prior_required'][:-11] in STAGES[:STAGES.index(n)]
    h,m,c10,c8,a4,f4,a1,f14,j,a6,f6,a2,l2,a12,l12,f121=stage
    assert h['scope']==m['scope']==s and h['owner']==m['owner']==a
    assert sorted(set(h['spectrum'])-set(h['exclusions']))==h['remaining']
    assert sorted(set(h['remaining'])-set(m['more_exclusions']))==m['remaining']
    rest=m['remaining'][:]
    for e,z in ((10,c10),(8,c8),(4,f4)):
        assert z['scope']==[*r,e] and z['closed'] is True and z['owner_remaining']==[]
        rest.remove(e);assert rest==z['remaining']
    assert a4['scope']==f4['scope'] and a4['owner']==f4['owner'] and a4['owner_remaining']==[1,4]
    assert a6['scope']==f6['scope']==[*r,6] and f6['closed'] is True and a6['remaining_scope']==f6['final_scope']
    rest.remove(6);assert rest==f6['remaining']==[1,2,12]
    assert a1['scope']==[*r,1] and a1['owner']==p and a1['owner_remaining']==[2,4]
    assert f14['scope']==[*r,1,p,4] and f14['closed'] is True and f14['owner_remaining']==[] and f14['primary_remaining']==[2]
    assert j['scope']==[*r,1,p,2] and j['owner_remaining']==[4,12] and j['nested_remaining']==[4,6,10]
    assert a2['scope']==l2['scope']==[*r,2] and a2['owner']==l2['owner'] and a2['owner_remaining']==l2['owner_remaining']==[1,4,6]
    assert a2['nested_owner']==l2['q4_owner'] and a2['nested_remaining']==[1,2] and l2['q4_remaining']==[1] and l2['q1_remaining']==[2,4,6]
    assert a12['scope']==l12['scope']==f121['scope']==[*r,12] and a12['owner']==l12['owner']==f121['owner']==p
    assert sorted(set(a12['owner_remaining'])-set(l12['exclusions']))==l12['owner_remaining']
    assert sorted(set(l12['owner_remaining'])-set(f121['exclusions']))==f121['owner_remaining']==[2,4]
    live=[[*j['scope'],j['owner'],4,j['nested_owner'],i] for i in j['nested_remaining']]
    live.append([*j['scope'],j['owner'],12])
    live.extend([*l2['scope'],l2['owner'],1,l2['q1_owner'],i] for i in l2['q1_remaining'])
    live.extend([*l2['scope'],l2['owner'],4,l2['q4_owner'],i] for i in l2['q4_remaining'])
    live.append([*l2['scope'],l2['owner'],6])
    live.extend([*f121['scope'],p,i] for i in f121['owner_remaining'])
    return dict(scope=s,owner=a,root_remaining=rest,root_excluded=sorted(set(h['spectrum'])-set(rest)),
                live_scopes=live,stages=list(STAGES),whole_closed=False,cold_replayed=replay)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--check',action='store_true');g.add_argument('--receipts-only',action='store_true');a=p.parse_args()
    print(json.dumps(compose(a.check),sort_keys=True),flush=True)
