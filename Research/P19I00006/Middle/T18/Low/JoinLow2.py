"""Cold union of the direct and decomposed f=2 exact receiver branches."""
import json,sys
from pathlib import Path
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from JoinLow1 import run
from ReplayLow import domain


def verify():
    assert __debug__
    f,u=2,40214467387
    direct=run(H/'ReplayLow.py',f)
    live,tail=domain(f,u)
    assert (direct['t'],direct['f'],direct['axis'],direct['strict_raw_tail'])==(18,f,u,tail)
    assert live==list(range(2,73,2)) and tail==146
    covered=set(direct['verified_exact_exponents'])
    assert set(direct['remaining_exact_exponents'])==set(live)-covered
    unresolved={}
    for e in (4,6,10,28):
        if e in covered:continue
        child=run(H/'ReplayLow.py',f,'--third-axis',e)
        assert (child['t'],child['f'],child['U_exponent'])==(18,f,e)
        subremaining=child['remaining']
        assert (child['status']=='PROVED')==(not subremaining)
        if e==28 and subremaining:
            extra=run(H.parent/'Low2c'/'ReplayLow2c.py')
            assert (extra['f'],extra['v40214467387'],extra['axis'],extra['strict_raw_tail'])==(2,28,3739,264)
            all28=set(range(2,132,2))
            verified=set(extra['closed_v3739'])
            assert set(extra['remaining_v3739'])==all28-verified and verified<=all28
            assert set(child['covered'])==all28-set(subremaining)
            subremaining=sorted(set(subremaining)-verified)
        if not subremaining:covered.add(e)
        else:unresolved[e]={'prime':child['pivot'],'remaining':subremaining}
    branch=H.parent/'Low2b'/'Replay.py'
    if 16 not in covered:
        child=run(branch)
        assert (child['key'],child['t'],child['f'],child['receiver'],child['e'])==([19,18],18,f,u,16)
        if child['status']=='PROVED' and child['whole_receiver_exponent'] is True and child['remaining']==[]:
            covered.add(16)
        else:
            unresolved[16]={'prime':child['pivot'],'remaining':child['remaining'],
                            'child_remaining':child['child_remaining']}
    remaining=sorted(set(live)-covered)
    return dict(key=[19,18],t=18,f=f,axis=u,covered=sorted(covered),remaining=remaining,
                known_descendants=unresolved,status='OPEN' if remaining else 'PROVED',
                whole_satellite_fiber=not remaining)


if __name__=='__main__':
    print(json.dumps(verify()),flush=True)
