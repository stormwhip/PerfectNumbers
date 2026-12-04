"""Exact bound and guarded carrier scan for h18's three live thinner leaves."""
from argparse import ArgumentParser
from pathlib import Path
from subprocess import run as child
from math import gcd,prod
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H18Linear import bank,context,init,O,factors,H,P,Q,R,T,S,B,windows


def scan_carrier(key,rows,known,ts,s,*,details=False,cap=2000000):
    assert 1<=cap<=3000000
    X,D,raw,J,ts,g,blocks=bank(rows,known,ts,s['absent_bases'],s.get('height_lower_bounds',()))
    U,paths=windows(X,D,raw,J,ts,g,blocks)
    out=[]
    for i,(u,ss) in enumerate(zip(U,paths)):
        rec=dict(source=i,coordinates=len(ss),paths=sum(map(len,ss.values())))
        if not ss:
            out.append(rec|dict(closed=True));continue
        if i==0:
            out.append(rec|dict(closed=False,guard='disjoint anonymous emitter'));continue
        k,Z,_=blocks[i-1]; b=(B//X).bit_length()+1
        if k==1 or gcd(Z,2*k*prod(ts))>1 or min(ts)<=b or min(a for w in ss.values() for _,a,_ in w)<=b:
            out.append(rec|dict(closed=False,guard='carrier assumptions'));continue
        cmd=[sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(HERE/'CarrierMITM.py')]
        x=child(cmd,check=True,text=True,input=json.dumps([ts,k,Z,u,list(ss.items()),cap,64,details]),stdout=-1)
        z=json.loads(x.stdout)
        out.append(rec|dict(scan=z,closed=z['closed']))
    return dict(scope=key,targets=ts,role='exterior_unnamed_linear_euler',
                cap=cap,sources=out,closed_exterior=all(x['closed'] for x in out))


def carrier(e,*,details=False,cap=2000000):
    init(); ex,rows,hints,s=context(e)
    known=set(hints)|set(factors(H))|set(O.primes(3000)); ts=(T,S,P,R if e==2 else Q)
    key=[18,H,*[v for pair in ex for v in pair]]
    return scan_carrier(key,rows,known,ts,s,details=details,cap=cap)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__); ap.add_argument('e',type=int,choices=(2,4,6)); ap.add_argument('--details',action='store_true');a=ap.parse_args()
    print(json.dumps(carrier(a.e,details=a.details),indent=2))
