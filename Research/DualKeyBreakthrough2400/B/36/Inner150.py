"""For a true linear Euler inside the compulsory block, prove impossible large j by all AP divisor bands with both cofactor and primary residue."""
from pathlib import Path
import sys,json,gzip
sys.path.insert(0,str(Path(__file__).resolve().parent));from Reserve256 import *
sys.path.insert(0,str(R/'UnifiedEvening2400/Lattice/SmallKeys'));import Powers

def run(h,lo,gen):
    P=1093 if h==256 else 398581;Z=sig(P,h);idx=h+1;m=P**lo;M=4*m;A=2*m-1;file=H/f'Inner-{h}-{lo}.json.gz'
    # q=-1 mod p^lo and 1 mod4. The coefficient n=(q+1)/(2 p^lo) is odd for every j>=lo, even when p|n.
    J=M*idx;r=A+M*((1-A)*pow(M,-1,idx)%idx);assert Z%idx==1 and gcd(Z,J)==1
    if gen:
        sys.path[:0]=[str(H.parent/'Tools/py'),str(R/'Conserved2400/Lead')];from LatticeGen import find
    ws=[] if gen else json.load(gzip.open(file));it=0
    for x in (r,Z*pow(r,-1,J)%J):
        z=x
        while z<=isqrt(Z):
            if gen:
                top=min(isqrt(Z),z<<16)
                for k in range(16):
                    try:w=find(Z,1,J,x,z,top);break
                    except ValueError:top=isqrt(top*z)
                else:raise ValueError((h,lo,len(str(z))))
                ws.append([top,w])
            else:top,w=ws[it]
            assert z<=top<=isqrt(Z);Powers.verify(Z,1,J,x,z,top,w);it+=1;z=top+1+(x-top-1)%J
    assert it==len(ws)
    if gen:file.write_bytes(gzip.compress(json.dumps(ws,separators=(',',':')).encode(),mtime=0))
    print('all interior linear depth >=',lo,'absent',h,'bands',it,flush=True)
if __name__=='__main__':assert __debug__;sys.set_int_max_str_digits(0);run(int(sys.argv[1]),int(sys.argv[2]),'--generate' in sys.argv)
