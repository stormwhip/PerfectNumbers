"""Decide interior Euler at all 34 low survivors by short interval-divisor witnesses."""
import sys,json,gzip
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from Joint156 import *
sys.path.insert(0,str(R/'UnifiedEvening2400/Lattice/SmallKeys'));import Powers

def run(gen):
    l=json.loads((H/'Role156.json').read_bytes());file=H/'Internal156.json.gz';ws=[] if gen else json.load(gzip.open(file));ix=0;cells=0
    if gen:
        sys.path[:0]=[str(H.parent/'Tools/py'),str(R/'Conserved2400/Lead')];from LatticeGen import find
    for i,j in l:
        m=p**i*t**j;M=4*m;q0=2*m-1
        if not any(inside_euler(q0,m,z) for _,_,z in blocks):continue
        cells+=1
        for _,idx,Z in blocks:
            # class q==1 mod idx, q==q0 mod 4m. At most sqrt Z needs to be searched, on q side OR complementary divisor.
            assert gcd(idx,M)==1 and gcd(Z,M*idx)==1 and Z%idx==1
            r=q0+M*((1-q0)*pow(M,-1,idx)%idx);P=M*idx
            for rr in (r,Z*pow(r,-1,P)%P):
                lo=rr
                while lo<=isqrt(Z):
                    if gen:
                        top=min(isqrt(Z),lo<<20)
                        for _ in range(16):
                            try:w=find(Z,1,P,rr,lo,top);break
                            except ValueError:top=isqrt(top*lo)
                        else:raise ValueError((i,j,idx))
                        ws.append([top,w]);
                    else:top,w=ws[ix]
                    assert lo<=top<=isqrt(Z);Powers.verify(Z,1,P,rr,lo,top,w);ix+=1;lo=top+1+(rr-top-1)%P
    assert ix==len(ws)
    if gen:file.write_bytes(gzip.compress(json.dumps(ws,separators=(',',':')).encode(),mtime=0))
    print('all Euler outside remaining 156/46 windows',cells,'AP bands',ix,flush=True)
if __name__=='__main__':assert __debug__;sys.set_int_max_str_digits(0);run('--generate' in sys.argv)
