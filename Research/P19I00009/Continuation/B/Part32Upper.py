"""Cold h32 alternate compulsory owner: exact upper cover, Q=2,4,6 remain."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H32Joint import Q,QH,run


def verify():
    assert __debug__
    rem=[2,4,6];done=[q for q in QH if q not in rem];assert len(done)==11
    for q in done:
        z=run(q);assert z['scope']==[12,32,Q,q] and z['closed']
        if q==8:
            assert z['pairs']==[335399,4064,47,48131] and z['qcuts']==6
            assert [a['stats'].get('crt',0) for a in z['carriers']]==[25246,18,0,5270]
        elif z.get('why')!='abundance':assert not any(z['pairs'])
        print(json.dumps(z,sort_keys=True),flush=True)
    return dict(scope=[12,32],owner=Q,spectrum=QH,closed_heights=done,remaining=rem,whole_closed=False)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
