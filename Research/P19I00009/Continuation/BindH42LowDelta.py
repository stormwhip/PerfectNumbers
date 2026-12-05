"""Deduct the sextic subtree and the seven separate direct leaves on two axes."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from Verify import command,subtract


def build():
    d=json.loads((HERE/'H42TwoAxesCheckpoint.json').read_bytes());s=[12,42,int(d['owner'])];a=d['owner=2'];b=a['owner=2'];ss=s+[2,int(a['owner']),2];p=int(b['owner']);name='H42DoubleSixCover.py';z=command(HERE/'F'/name);path=ss+[p,6];assert z['scope']==path and z['closed'] and [v['scope'] for v in z['leaves']]==[path+[z['split']['owner'],e] for e in z['split']['spectrum']] and all(v['closed'] for v in z['leaves']);b['open']=sorted(subtract(set(b['open']),[6]));b['closed']=sorted(b['closed']+[6]);b['proofs'].append('Continuation/F/'+name)
    for axis,root,name in [(b,ss,'H42DoubleUpperDelta.py'),(d['owner=10'],s+[10],'H42TenUpperDelta.py')]:
        z=command(HERE/'F'/name);p=int(axis['owner']);cut=z['closed'];assert z['scope']==root and z['owner']==p and [v['scope'] for v in z['leaves']]==[root+[p,e] for e in cut] and all(v['closed'] for v in z['leaves']);axis['open']=sorted(subtract(set(axis['open']),cut));axis['closed']=sorted(axis['closed']+cut);axis['proofs'].append('Continuation/F/'+name)
    return d

if __name__=='__main__':
    d=build();dest=HERE/'H42LowDeltaCheckpoint.json'
    if sys.argv[1:]==['--write']:dest.write_text(json.dumps(d,sort_keys=True,indent=2)+'\n',encoding='ascii')
    else:assert sys.argv[1:]==['--check'] and d==json.loads(dest.read_bytes())
    print(d['owner=2']['owner=2']['open'],d['owner=10']['open'])
