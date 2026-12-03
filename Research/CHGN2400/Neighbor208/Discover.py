"""Only fill exact uncovered h208 intervals; optional FLINT discovery."""
import argparse
import gzip
import json
from math import comb,gcd
from pathlib import Path
import sys
from time import perf_counter

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'.deps'))
from flint import fmpz_mat
from Replay import check_new,need
from importlib.util import spec_from_file_location,module_from_spec
spec=spec_from_file_location('_chgn_core',HERE.parent/'Verify.py')
C=module_from_spec(spec);spec.loader.exec_module(C)


def basis(n,c,h,k):
    # Translate by multiples of n to reduce basis difficulty. The verifier
    # uses nonnegative c, spanning the identical integer lattice.
    return C.row_polynomials(n,c if c<=n//2 else c-n,h,k)


def cubic_upper(n,D,X,h,k):
    return (h*2**((h+2)//4))**h*n**(k*(k+1)//2)*X**(h*(h-1)//2) < D**(h*k)


def proof(n,m,r,lo,hi,h,k,attempted):
    _,X,D,c=C.window_parameters(n,m,r,lo,hi)
    powers=[X**j for j in range(h)]
    b=[[a*powers[j] for j,a in enumerate(row)]+[0]*(h-len(row))
       for row in basis(n,c,h,k)]
    attempted.append((h,k,max(abs(x).bit_length() for row in b for x in row)))
    out=fmpz_mat(b).lll()
    short=[]
    for i in range(h):
        row=[int(out[i,j]) for j in range(h)]
        if not 0<sum(map(abs,row))<D**k:continue
        a=[]
        for val,scale in zip(row,powers):
            x,rem=divmod(val,scale)
            need(not rem,'bad LLL column scaling');a.append(x)
        short.append(a)
        if len(short)>=2:break
    return [h,k,short] if short else None


def tile(key,max_h,max_windows,trial):
    n,m,r,start,end=key
    ws=[]; pending=[(start,end)];tries=[]
    while pending:
        lo,hi=pending.pop()
        if hi-lo<16:
            ws.append([hi,'direct']);continue
        _,X,D,_=C.window_parameters(n,m,r,lo,hi)
        variants=[]
        for h in range(3,max_h+1):
            for k in range(1,h):
                if cubic_upper(n,D,X,h,k):variants.append((h,k))
            if variants:break
        if not variants and trial:
            # A determinant condition is merely sufficient. Compare its
            # integer bit-length deficit to prioritize genuine near misses.
            ranked=[]
            for h in range(3,max_h+1):
                for k in range(1,h):
                    target=D**(k*h)
                    det=n**(k*(k+1)//2)*X**(h*(h-1)//2)
                    ranked.append(((det.bit_length()-target.bit_length())/h,h,k))
            variants=[(h,k) for _,h,k in sorted(ranked)[:trial]]
        p=None
        for h,k in variants:
            p=proof(n,m,r,lo,hi,h,k,tries)
            if p is not None:
                hits=C.verify_window(n,m,r,lo,hi,p)
                # True divisors must be returned in cold replay, not assumed impossible.
                if hits: print('divisor hits',len(hits),flush=True)
                break
        if p is not None:
            ws.append([hi,p]);continue
        mid=(lo+hi)//2
        pending.extend([(mid+1,hi),(lo,mid)])
        if len(ws)+len(pending)>max_windows:
            raise ValueError(f'h208 discovery window cap ({max_windows}), {len(tries)} reductions')
    list(check_new(tuple(key),ws))
    return ws,tries


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('indices',nargs='*',type=int)
    p.add_argument('--max-h',type=int,choices=range(3,65),default=16)
    p.add_argument('--max-windows',type=int,default=4096)
    p.add_argument('--trial',type=int,default=0)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    gaps=json.loads((HERE/'Gaps.json').read_bytes());records=[]
    for i in a.indices or range(len(gaps)):
        t=perf_counter()
        ws,tries=tile(gaps[i],a.max_h,a.max_windows,a.trial)
        records.append([gaps[i],ws]);print(i,'windows',len(ws),'max dim',max((t[0] for t in tries),default=0),
            'largest matrix entry bits',max((t[2] for t in tries),default=0),'seconds',round(perf_counter()-t,2),flush=True)
    raw=json.dumps(dict(version=1,gaps=records),separators=(',',':')).encode('ascii')+b'\n'
    a.output.write_bytes(gzip.compress(raw,compresslevel=9,mtime=0))


if __name__=='__main__':main()
