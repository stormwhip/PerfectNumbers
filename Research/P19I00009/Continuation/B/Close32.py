"""Cold bind all accepted h32 layers and the last eight compulsory D heights."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys,subprocess
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H32LastD import B,D,PS,run
from Close32W2 import emit

STAGES=(
 ('Part32Upper', [2,4,6]),('Part32V',[2,6]),('Part32W1',None),('Close32W2',None),('Close32V2',None),
 ('Close32Q2',[4,6]),('Part32Sides',[2,4,6]),('Part32H10',[4,6]),('Cut32Q6H6',[4,6]),
 ('Cut32Q4G8',[4,6]),('Close32Q6',[4]),('Cut32Q4H6',[4]),('Part32Q4G6',[4]),
)


def accepted():
    out={}
    for name,_ in STAGES:
        z=subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(HERE/(name+'.py')),'--check'],
                         stdout=subprocess.PIPE,check=True,text=True)
        got=json.loads(z.stdout.strip().splitlines()[-1]);assert got==json.loads((HERE/(name+'Receipt.json')).read_bytes()),name
        out[name]=got
    assert out['Part32Upper']['scope']==[12,32] and out['Part32Upper']['remaining']==[2,4,6]
    for name,exponent in (('Close32Q2',2),('Close32Q6',6)):
        assert out[name]['scope']==[12,32,B.Q,exponent] and out[name]['closed']
    assert out['Cut32Q4H6']['scope']==[12,32,B.Q,4,B.G,2,B.H,6] and out['Cut32Q4H6']['closed']
    assert out['Part32Q4G6']['scope']==[12,32,B.Q,4,B.G,6] and out['Part32Q4G6']['primary_remaining']==[2]
    return list(out)


def last():
    assert __debug__
    floors={1:2556,2:2633,6:2759,8:2936,10:3114}
    s=[12,32,B.Q,4,B.G,6,B.P,2]
    for e in PS:
        z=run(e,'TSQ' if e==1 else 'TSG' if e==2 else 'TSA')
        if e in floors:assert z['floor']==floors[e]
        if e==1:assert z['why']=='fixed_euler'
        if e==2:assert z['pairs']==[3562,0,0,0] and z['carriers'][0]['stats']['crt']==258
        emit(z,[*s,D,e])
    return dict(final_scope=s,final_owner=D,final_exponents=PS,final_remaining=[])


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);q=p.add_mutually_exclusive_group(required=True)
    q.add_argument('--check',action='store_true');q.add_argument('--last',action='store_true');a=p.parse_args()
    z=last()
    if a.check:z.update(scope=[12,32],whole_closed=True,remaining=[],prior_replayed=accepted())
    else:z.update(scope=z['final_scope'],closed=True,whole_closed=False,prior_required='Part32Q4G6.py --check')
    print(json.dumps(z,sort_keys=True),flush=True)
