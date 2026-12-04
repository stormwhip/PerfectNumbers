"""Bind the exact anchor-2/x8 fixed-Euler descendant exclusion only."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X8FixedEuler import run as parent
from X8FinalSexticPacket import run as tail, read, S, Q, LIVE


def run(cold):
    a=parent(cold);b=tail(cold)
    assert a['fixed_euler_closed_heights']==[2,8,10,12] and len(a['fixed_euler_open'])==1
    r=a['fixed_euler_open'][0];assert r['scope']==b['scope']==S and r['owner']==Q and b['closed'] and b['terminal_heights']==LIVE
    # The parent supplies the exhaustive compulsory-owner spectrum. Bind
    # each of those exact heights to the tail's own results, not only to
    # the remaining Q=2 scope. This read never duplicates a cold run.
    d=read('X8SexticTailReceipt.json','X8SexticTail.py',[],False)
    assert (d['scope'],d['owner'],d['open'])==(S,Q,[2])
    assert r['heights']==[2,4,6,8,10] and [z['scope'] for z in d['results']]==[S+[Q,k] for k in r['heights']]
    assert [z['scope'][-1] for z in d['results'] if not z['proof']['closed']]==[2]
    assert b['scope'][:5]==a['scope'] and b['scope'][6]==1 and a['primary_remaining']==[1,4,6]
    return dict(scope=b['scope'][:7],cold=cold,closed=True,root_scope=a['scope'],root_remaining=[k for k in a['primary_remaining'] if k!=1],new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');a=p.parse_args();print(json.dumps(run(a.cold),sort_keys=True))
