"""Cold covers h52 last two side branches Q8/R2 and Q2/R4, leaves Q2/R2."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H52Tertiary import OWNER,FIFTH,R2W2,R4W2,run,P
from H58Fourth import NEW,SPEC
from H58Fifth import SIXTH_FACT


def line(z,sc):
    assert z['closed'] and z['scope']==sc
    print(json.dumps(z,sort_keys=True),flush=True)


def verify():
    assert __debug__
    roots={}
    for b,c in ((8,2),(2,4)):
        w=NEW[2][0][-1] if c==2 else SPEC[2][1][-1]
        ds=list(range(2,15 if b==8 else 17,2));us=FIFTH[b,c];v=(R2W2 if c==2 else R4W2)[-1]
        sc=[12,52,P,2,40043070799,b,OWNER[b],c,w]
        for d in ds[1:]:line(run(b,c,'fourth' if d==6 else 'carrier',d=d),[*sc,d])
        for u in us:
            if b==8 and u==2:continue
            z=run(b,c,'fifth' if u==2 else 'carrier',d=2,u=u)
            if u==2:
                assert z['pairs']==[236421,81083,488] and z['qcuts']==4
                assert [x['stats'].get('crt',0) for x in z['carriers']]==[7172,4078,0]
                assert all(x['complete'] and not x['open'] for x in z['carriers'])
            line(z,[*sc,2,v,u])
        sixth=[]
        if b==8:
            x=SIXTH_FACT[-1];xs=[2,4,6,8,10]
            for e in xs:
                z=run(b,c,d=2,u=2,sixth=e);assert z['why']==('reserve' if e==10 else 'abundance')
                line(z,[*sc,2,v,2,x,e])
            sixth=[x,xs]
        roots[f'{b}:{c}']=dict(fourth=[w,ds],fifth=[v,us],sixth=sixth)
    return dict(scope=[12,52,P,2],whole_closed=False,closed_subaxes=roots,secondary_remaining=[2],
                tertiary_remaining={2:[2]},prior_required='Close52Q2R6.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
