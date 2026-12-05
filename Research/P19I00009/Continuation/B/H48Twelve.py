"""Exact h48 primary twelve via two independently authenticated partial factors."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import H48Paid as A


def check():
    assert __debug__
    a=(25745632823,255318596209); s=378869
    A.prep70(2); old=A.SHORT; rg=A.O.owner_registry()
    assert all(rg(v) for v in (*a,s))
    assert A.part(A.S,49)%s==0 and A.part(A.P,13)%(13*a[0]*a[1])==0
    A.SHORT=(*old,s,*a)
    try:z=A.evaluate(12)
    finally:A.SHORT=old
    assert z['scope']==[12,48,A.P,12] and z['floor']==2613 and z['closed']
    assert not any(z[k] for k in ('interior','named','free'))
    assert [t.get('crt',0) for ok,n,t in z['carriers'] if ok and not n]==[2098,618,24]
    return z


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(check(),sort_keys=True),flush=True)
