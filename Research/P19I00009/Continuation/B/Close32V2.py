"""Cold finish the h32 Q2/V2 W complement after three certified low cuts."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H32Joint import E,R,Q,V,W,run,setup
from Close32W2 import emit


def verify():
    assert __debug__
    r={**setup(),Q:2,V:2};ws=E.split(r,W)
    assert ws==[1,2,4,5,6,8,9,10,12,13,14,16,17] and R.C.valuation(E.state(r)[2],W)==1
    for w in ws[3:]:
        use=w in (6,8,10);z=run(2,v=2,w=w,mode='latest' if use else 'both',paid=use)
        if w==6:
            assert z['pairs']==[96904,0,0] and z['qcuts']==9
            assert [a['stats'].get('crt',0) for a in z['carriers']]==[12470,0,0]
        elif w in (8,10):assert not any(z['pairs'])
        emit(z,[12,32,Q,2,V,2,W,w])
    return dict(scope=[12,32,Q,2,V,2],closed=True,whole_closed=False,owner=W,exhausted=ws,tertiary_remaining=[6],
                prior_required=['Part32V.py --check','Part32W1.py --check','Close32W2.py --check'])


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
