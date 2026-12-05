"""Cover h48 primary quartic using its exact second and third owner axes."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys,subprocess
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from H48Quartic import initial,tertiary,run,P


def load(f,*args):
    return json.loads(subprocess.check_output([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(HERE/f),*args]))


def check():
    assert __debug__
    _,q,ax=initial(4);m,tx=tertiary(None)
    assert q==2381199103376877204150795161 and m==764129755702923013
    assert 2 in ax and len(ax)==12 and tx==[1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22]
    s=[12,48,P,4,q]; qs=[]; ts=[]
    for j in ax:
        if j==2:continue
        z=load('H48Nested.py','4',str(j),'--variant','both','--worker')
        assert z['scope']==s+[j] and z['closed']; qs.append(z)
    for j in tx:
        z=load('H48Quartic.py',str(j),'--variant','old' if j%2==0 else 'both','--worker')
        assert z['scope']==s+[2,m,j] and z['closed']; ts.append(z)
    return dict(scope=s[:4],owner=q,exhausted=ax,tertiary_owner=m,tertiary_exhausted=tx,secondary_cases=qs,tertiary_cases=ts,closed=True)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(check(),sort_keys=True),flush=True)
