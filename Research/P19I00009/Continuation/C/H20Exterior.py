"""Anonymous exterior h20 role: exact window generation and guarded carrier CRT."""
from argparse import ArgumentParser
from collections import defaultdict
from fractions import Fraction
from itertools import product
from math import gcd,isqrt,prod
from pathlib import Path
from subprocess import run as child
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H20Interior import B,context

SCAN='''import sys,json
sys.path.insert(0,sys.argv[1])
from Carrier import scan
p,k,Z,U,s,cap=json.load(sys.stdin)
s={tuple(v):w for v,w in s}
w={v:min(a for _,a,b in w) for v,w in s.items()}
print(json.dumps(scan(p,k,Z,U,w,100001,64,cap,s,False,True,True)))'''


def windows(X,D,raw,J,ts,g,blocks):
    vectors=sorted((prod(p**i for p,i in zip(ts,v)),v) for v in product(*(range(k+1) for k in g)))
    Y=prod(ts)
    J0=prod(z for _,_,z in blocks)
    U=[B//(X*D*J*J0),*(B//(X*(D//Z)*J*(J0//z)) for _,Z,z in blocks)]
    ans=[defaultdict(list) for _ in U]
    for M,ix in vectors:
        q0=max(5,2*M-1); hi=min(int(Fraction(B*M*M,raw)),B//(X*D*J))
        if hi<q0:continue
        Hmin=Fraction(2*q0*q0)*raw/(3*B*M*M)
        Hmax=(3*max(U)-1)//(2*q0*q0)
        if Hmin>Hmax:continue
        for H,v in vectors:
            if H<Hmin:continue
            if H>Hmax:break
            if any(a+b>c for a,b,c in zip(ix,v,g)):continue
            lim=min(hi,isqrt(int(Fraction(3*B*M*M*H,2*raw))))
            for d,u in enumerate(U):
                if not u:continue
                cap=min(lim,isqrt((3*u-1)//(2*H)))
                if cap<q0:continue
                a=(q0+2*M)//(2*M);a+=a%2==0
                high=(cap+1)//(2*M);high-=high%2==0
                while a<=high and gcd(a,Y)>1:a+=2
                while high>=a and gcd(high,Y)>1:high-=2
                if a<=high:ans[d][v].append((M,2*M*a-1,2*M*high-1))
    return U,ans


def run(cap=2000000,h=20,*,mitm=False,per_class=64,details=False):
    assert __debug__ and 1<=cap<=3000000 and 1<=per_class<=50000
    assert mitm or (per_class==64 and not details)
    key,X,D,raw,J,ts,g,blocks=context(h)
    U,paths=windows(X,D,raw,J,ts,g,blocks)
    rows=[]
    for i,(u,ss) in enumerate(zip(U,paths)):
        data=dict(source=i,coordinates=len(ss),paths=sum(map(len,ss.values())))
        if not ss:
            rows.append(data|dict(closed=True));continue
        if i==0:
            rows.append(data|dict(closed=False,guard='disjoint anonymous emitter'));continue
        k,Z,_=blocks[i-1]
        # Both the Euler prime and each receiver must exceed the height cap
        # for the scanner's nonramified order exclusions to apply.
        bound=(B//X).bit_length()+1
        if k==1 or gcd(Z,prod(ts)*2*k)>1 or min(ts)<=bound or min(a for w in ss.values() for _,a,_ in w)<=bound:
            rows.append(data|dict(closed=False,guard='unproved carrier order assumptions'));continue
        cmd=[str(HERE/'CarrierMITM.py')] if mitm else ['-c',SCAN,str(HERE.parent/'A')]
        out=child([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',*cmd],
                    check=True,text=True,input=json.dumps([ts,k,Z,u,list(ss.items()),cap]+([per_class,details] if mitm else [])),stdout=-1)
        z=json.loads(out.stdout)
        rows.append(data|dict(scan=z,closed=z['closed'] if mitm else not any(z[k] for k in ('guarded','oversize','divisors'))))
    return dict(scope=key,role='exterior_unnamed_linear_euler',class_cap=cap,sources=rows,
                closed_exterior=all(r['closed'] for r in rows),whole_scope_closed=False)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--class-cap',type=int,default=2000000)
    ap.add_argument('--check',action='store_true')
    ap.add_argument('height',type=int,nargs='?',choices=(14,20),default=20)
    ap.add_argument('--mitm',action='store_true')
    ap.add_argument('--per-class',type=int,default=64)
    a=ap.parse_args();out=run(a.class_cap,a.height,mitm=a.mitm,per_class=a.per_class)
    suffix='MITM' if a.mitm else ''
    if a.per_class!=64:suffix+=str(a.per_class)
    receipt=HERE/f'H{a.height}Exterior{suffix}Receipt.json'
    if a.check:assert out==json.loads(receipt.read_bytes())
    print(json.dumps(out,indent=2))
