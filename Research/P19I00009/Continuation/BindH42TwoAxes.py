"""Replay/check the first joint checkpoint on BOTH surviving h42 primary values."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from Verify import command,subtract


def build():
    d=json.loads((HERE/'H42SquareMiddleCheckpoint.json').read_bytes());a=d['owner=2'];assert d['open']==[2,10] and a['open']==[2];s=[12,42,int(d['owner'])]
    for target,key,root,name in [(a,'owner=2',s+[2,int(a['owner']),2],'H42DoubleTails.py'),(d,'owner=10',s+[10],'H42TenUpper.py')]:
        assert key not in target;z=command(HERE/'F'/name);ax=z['split'];p=ax['owner'];cut=z['closed'];remaining=sorted(subtract(set(ax['spectrum']),cut));assert z['scope']==root and remaining==z['remaining'] and all(v['closed'] for v in z['leaves']) and [v['scope'] for v in z['leaves']]==[root+[p,e] for e in cut]
        target[key]=dict(owner=str(p),open=remaining,closed=cut,tail=ax['first_unaffordable'],proofs=['Continuation/F/'+name])
    return d


if __name__=='__main__':
    d=build();p=HERE/'H42TwoAxesCheckpoint.json'
    if sys.argv[1:]==['--write']:p.write_text(json.dumps(d,sort_keys=True,indent=2)+'\n',encoding='ascii')
    else:assert sys.argv[1:]==['--check'] and d==json.loads(p.read_bytes())
    print(d['owner=2']['owner=2']['open'],d['owner=10']['open'])
