"""Cold-replay later h30 reductions against the frozen Scoped30 frontier."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Scoped30 import compose,load

STAGES=('Cut30A1J4I4','Cut30A1J4I10','Cut30A1J4I6','Cut30A2Q4K1','Part30A2Q1','Cut30A2Q1L2','Part30A2Q6','Cut30A12P4','Part30A12P2')


def check(replay=False,replay_base=False):
    assert __debug__
    baseline=compose(replay_base);v=[load(n,replay) for n in STAGES];live=[x[:] for x in baseline['live_scopes']]
    assert baseline['whole_closed'] is False and len(live)==11 and all(x['whole_closed'] is False for x in v)
    a,b,c,d,e,f,g,h,i=v
    for z in (a,b,c):
        assert z['scope']==live[0][:-2] and z['owner']==live[0][-2] and len(z['exclusions'])==1
        live.remove([*z['scope'],z['owner'],*z['exclusions']]);assert sorted(x[-1] for x in live if x[:-2]==z['scope'])==z['owner_remaining']
    assert c['closed'] is True and c['j_remaining']==[12]
    assert d['closed'] is True and d['owner_remaining']==[] and d['q_remaining']==[1,6];live.remove(d['scope'])
    for k in (2,4,6):live.remove([*e['scope'],e['owner'],k])
    assert e['owner_remaining']==[2] and e['nested_remaining']==[2,4]
    assert f['scope']==[*e['scope'],e['owner'],2,e['nested_owners']['2'],2] and f['closed'] is True and f['owner_remaining']==[]
    assert sorted(set(e['nested_remaining'])-{f['scope'][-1]})==f['l_remaining']==[4]
    live.extend([*f['scope'][:-1],q] for q in f['l_remaining'])
    live.remove(g['scope']);assert g['owner_remaining']==[4,6]
    live.extend([*g['scope'],g['owner'],q] for q in g['owner_remaining'])
    live.remove(h['scope']);assert h['closed'] is True and h['owner_remaining']==[] and h['primary_remaining']==[2]
    assert i['scope']==[*h['scope'][:-1],*h['primary_remaining']];live.remove(i['scope'])
    live.extend([*i['scope'],i['owner'],q] for q in i['owner_remaining'])
    assert len(live)==9 and len({tuple(x) for x in live})==len(live)
    return dict(scope=baseline['scope'],whole_closed=False,root_remaining=baseline['root_remaining'],live_scopes=live,
                addendum_stages=list(STAGES),addendum_cold_replayed=replay,base_cold_replayed=replay_base)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--check',action='store_true',help='replay addendum; caller must separately bind base cold results');g.add_argument('--all',action='store_true',help='replay base and addendum');g.add_argument('--receipts-only',action='store_true');a=p.parse_args()
    print(json.dumps(check(a.check or a.all,a.all),sort_keys=True),flush=True)
