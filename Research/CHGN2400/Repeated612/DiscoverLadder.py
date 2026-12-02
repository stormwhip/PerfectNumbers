"""Discover a finite multiplicity-specific CHGN lattice receipt using FLINT."""
import argparse
import gzip
import json
from pathlib import Path
import sys

from VerifyLadder import A,HERE,first_root,progression,rows,verify_record,window
from Discover import admissible_window,fmpz,fmpz_mat,lll_proof
from Verify import ceildiv,sides,verify_window,window_parameters


def widest(s,r,lo,hi,m,cap):
    D=s*lo+r
    best=min(hi,lo+15),0,0
    for h in range(m+1,cap+1):
        T=h*(h-1)//2
        margin=(h*2**((h+2)//4))**h
        for u in range(1,(h-1)//m+1):
            bound=(D**(m*u*h)-1)//(margin*A**(m*u*(u+1)//2))
            threshold=max(1,(best[0]-lo+2)//2)
            if bound < threshold**T:continue
            end=min(hi,lo+2*int(fmpz(bound).root(T)))
            if end > best[0]:
                best=end,h,u
                if end==hi:return best
    return best


def lattice(s,r,lo,hi,h,u,m):
    _,W,D,c=window_parameters(A,s,r,lo,hi)
    X=[W**j for j in range(h)]
    mat=[[p*X[j] for j,p in enumerate(row)] + [0]*(h-len(row)) for row in rows(c,h,u,m)]
    short=fmpz_mat(mat).lll()
    norm,i=min((sum(abs(short[i,j]) for j in range(h)),i) for i in range(h))
    if not 0 < norm < D**(m*u):raise ValueError('no short polynomial')
    a=[]
    for j,x in enumerate(X):
        q,rem=divmod(int(short[i,j]),x)
        if rem:raise ValueError('column scaling did not divide exactly')
        a.append(q)
    return [h,u,a]


def tile(s,r,lo,end,m,cap):
    windows=[]
    while lo<=end:
        if m==1:
            hi,h,u=admissible_window(A,s,r,lo,end,cap)
            proof=lll_proof(A,s,r,lo,hi,h,u) if h else 'direct'
            if proof is None or verify_window(A,s,r,lo,hi,proof):
                raise ValueError('missing simple-divisor exclusion')
        else:
            hi,h,u=widest(s,r,lo,end,m,cap)
            proof=lattice(s,r,lo,hi,h,u,m) if h else 'direct'
            if not window(s,r,lo,hi,proof,m):raise ValueError('genuine repeated divisor')
        windows.append([hi,proof]);lo=hi+1
        if len(windows)>160:raise ValueError('exhausted discovery window cap')
    return windows


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('m',type=int,choices=range(1,5));p.add_argument('depth',type=int)
    p.add_argument('--max-h',type=int,choices=range(5,65),default=18)
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args();m,b=args.m,args.depth
    s,roots=progression(b)
    classes=[]
    for a in roots:
        if m==1:
            ws=[tile(s,r,lo,end,m,args.max_h) for r,lo,end in sides(A,s,a)]
            print(m,b,'class',len(classes),[len(w) for w in ws],flush=True)
        else:
            ws=tile(s,a,ceildiv(2-a,s),(first_root(A,m)-a)//s,m,args.max_h)
            print(m,b,'class',len(classes),len(ws),flush=True)
        classes.append(ws)
    record=dict(multiplicity=m,depth=b,classes=classes)
    verify_record(record)
    raw=json.dumps(dict(version=1,records=[record]),separators=(',',':')).encode('ascii')+b'\n'
    args.output.write_bytes(gzip.compress(raw,compresslevel=9,mtime=0))


if __name__=='__main__':main()
