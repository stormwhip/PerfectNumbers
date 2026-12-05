"""Cold replay complete primary heights 6 and 8 in f12 / h60."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Mixed60 import P,Q,accepted,exterior
from MidNext import AFTER


def verify():
    assert __debug__
    earlier=accepted()
    assert earlier['scope']==[12,60] and earlier['primary_owner']==P
    done=set()
    for a,spec,cuts,crts in ((6,[2,4,6],14,[888,300,0]),(8,[2,4,6,8],20,[0,0,0])):
        child=earlier['children'][a]
        assert child['owner']==Q[a] and child['spectrum']==spec
        assert child['remaining']==[2] and child['closed_heights']==spec[1:]
        z=exterior(a)
        assert z['scope']==[12,60,P,a,Q[a],2] and z['closed']
        assert not any(z[k] for k in ('named','interior','free','free_div')) and z['qcuts']==cuts
        assert [g['d'] for g in z['carriers']]==[13,61,3]
        assert all(g['complete'] and not g['open'] for g in z['carriers'])
        assert [g['stats'].get('crt',0) for g in z['carriers']]==crts
        done.add(a);print(json.dumps(z,sort_keys=True),flush=True)
    assert done=={6,8} and done<=set(AFTER)
    remains=sorted(set(AFTER)-done);assert remains==[1,2,4,10,12]
    return dict(scope=[12,60],status='OPEN',whole_closed=False,
                primary_owner=P,closed_heights=sorted(done),remaining=remains,
                prior_required='Mid.py --accepted plus MidNext.py --check')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--check',action='store_true',required=True)
    p.parse_args();print(json.dumps(verify(),sort_keys=True),flush=True)
