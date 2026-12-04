"""Final cold h12 J² complement; optionally replay the entire h12 proof."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys,subprocess
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H12Joint import A,J,N,M,U4,B,setup,run
from Close32W2 import emit

STAGES=('Part12Upper','Cut12D2','Part12D4','Close12Q2','Part12Q4','Part12Q6','Close12Q6','Part12Q4More','Cut12J6','Cut12J4','Cut12M2')


def prior():
    for name in STAGES:
        x=subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(HERE/(name+'.py')),'--check'],
                         stdout=subprocess.PIPE,check=True,text=True)
        got=json.loads(x.stdout.rstrip().splitlines()[-1]);assert got==json.loads((HERE/(name+'Receipt.json')).read_bytes()),name
    return list(STAGES)


def last():
    assert __debug__
    s=[12,12,A,4,J,2];r={**setup(),A:4,J:2};ns=B.E.split(r,N)
    assert ns==list(range(2,17,2)) and B.R.C.valuation(B.E.state(r)[2],N)==1
    ms=B.E.split({**r,N:2},M);assert ms==list(range(2,15,2)) and B.R.C.valuation(B.E.state({**r,N:2})[2],M)==1
    us=B.E.split({**r,N:4},U4);assert us==[1,2,4,5] and B.R.C.valuation(B.E.state({**r,N:4})[2],U4)==1
    for n in ns:
        if n==2:
            # M² is independently replayed by Cut12M2 and is not counted twice.
            for a in ms[1:]:
                z=run(4,'TSAM' if a==6 else 'TSM',je=2,ne=2,me=a)
                if a==6:assert z['floor']==2698 and z['pairs']==[0,0,0] and z['qcuts']==7
                emit(z,[*s,N,n,M,a])
        elif n==4:
            for a in us:
                z=run(4,{1:'TSAN',2:'TSU',4:'TSU',5:'TSU'}[a],je=2,ne=4,ue=a)
                if a==1:assert z['why']=='fixed_euler' and z['floor']==2671
                if a==2:assert z['floor']==2658 and z['pairs']==[0,0]
                emit(z,[*s,N,n,U4,a])
        else:
            z=run(4,'TSAJN' if n in (6,8) else 'TSN',je=2,ne=n)
            if n==6:
                assert z['floor']==2644 and z['pairs']==[220563,0,0] and z['qcuts']==21
                assert [x['stats'].get('crt',0) for x in z['carriers']]==[27504,0,0]
            if n==8:assert z['floor']==2891 and z['pairs']==[0,0,0]
            emit(z,[*s,N,n])
    return dict(final_scope=s,final_owner=N,final_spectrum=ns,nested_owners={2:M,4:U4},
                nested_spectra={2:ms,4:us},final_remaining=[])


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--check',action='store_true');g.add_argument('--last',action='store_true');a=p.parse_args()
    z=last()
    if a.check:z.update(scope=[12,12],remaining=[],whole_closed=True,prior_replayed=prior())
    else:z.update(scope=z['final_scope'],closed=True,whole_closed=False,prior_required=['Cut12J4.py --check','Cut12M2.py --check'])
    print(json.dumps(z,sort_keys=True),flush=True)
