"""Unequal reserve at multiplicity one / repeated factors, with polynomial proof for each actual block class."""
from pathlib import Path
import sys,json,gzip
sys.path.insert(0,str(Path(__file__).resolve().parent));from Reserve256 import *
sys.path.insert(0,str(R/'UnifiedEvening2400/Lattice/SmallKeys'));import Powers

def run(f,g,case,mode):
    # If D has little repeated-prime mass we may reserve the stronger f on c=1; otherwise reserve stronger g on c>=2. Real cube/square-completion means these two subdomains cannot be assumed disjoint without D's factorization.
    # For c>=2 use new ratio: if c odd or h>c, missing c/(f) conservatively rounded against exactly the available discrete reserve. Terms of c too large enforce multiplicity bounds. For each c independently current branch uses exact parity h even (ordinary rows): if c is odd, h>=c+1; if c even, h>=c. Distinct from pooled old c'=2 cap which uses c<=h even without the order condition.
    filename=H/f'Fraction-{f}-{g}-{case}.json.gz';ws=[] if mode!='verify' else json.load(gzip.open(filename));it=0;tests=0;bands=0;cap=255
    if mode=='gen':sys.path[:0]=[str(H.parent/'Tools/py'),str(R/'Conserved2400/Lead')];from LatticeGen import find
    for c in range(1,120):
        if R0**c>D:break
        if case==1 and c!=1 or case==2 and c==1:continue
        # Only if o=3 and h=2 can be severely discounted, hence c<=2. More generally minimal e constrained by order+true multiplicity.
        den=f if c==1 else g
        hi0=root(D//R0,c);ell=257
        for o in (z for z in divisors(p-1) if z>1 and z%2):
            e=(max(c+1,o)+o-1)//o*o-1
            if e%2:e+=o
            e=max(2,e);power=e*den-c
            if power<=0:continue
            if (R0.bit_length()-1)*power>=p.bit_length()*cap*2*den:continue
            # primitive supplies, since internal r large => o*p contributes more than B. For o=1, if it supplies p only via p|h+1, minimum r^(p-1)>B too.
            assert (R0.bit_length()-1)*(p-1)>B.bit_length()
            for j,m,rr in root_levels(p,o,cap):
                period=514*m;ls=[r+m*((1-r)*pow(m,-1,514)%514) for r in rr];ls=[R0+(r-R0)%period for r in ls]
                if min(ls)>hi0:break
                if (min(ls).bit_length()-1)*power>=m.bit_length()*2*den or min(ls)**power>=m**(2*den):continue
                gcd0=gcd(power,2*den);hi=min(hi0,root(m**(2*den//gcd0)-1,power//gcd0));
                for lo in ls:
                    if lo>hi:continue
                    k=max((D+hi**c-1)//hi**c,R0);hiK=D//lo**c;k+=(D*pow(lo,-c,period)-k)%period;n=(hi-lo)//period+1;nk=max(0,(hiK-k)//period+1)
                    if min(n,nk)<=4000:
                        tests+=min(n,nk)
                        if mode!='scan':
                            if n<=nk:
                                for t in range(lo,hi+1,period):assert D%t**c
                            else:
                                for u in range(k,hiK+1,period):
                                    if D%u==0:
                                        t=root(D//u,c);assert t**c*u!=D or t%period!=lo%period or not lo<=t<=hi
                        continue
                    bands+=1
                    if mode=='scan':continue
                    z=lo
                    while z<=hi:
                        if mode=='gen':
                            top=min(hi,z<<16)
                            for it0 in range(16):
                                try:w=find(D,c,period,lo%period,z,top);break
                                except ValueError:top=isqrt(top*z)
                            else:raise ValueError((c,o,j,len(str(lo)),len(str(hi))))
                            ws.append([top,w])
                        else:top,w=ws[it]
                        assert z<=top<=hi;Powers.verify(D,c,period,lo%period,z,top,w);it+=1;z=top+1+(lo-top-1)%period
    if mode=='gen':filename.write_bytes(gzip.compress(json.dumps(ws,separators=(',',':')).encode(),mtime=0))
    assert it==len(ws);print('ordinary exact multiplicity reserve',f,g,case,'tests',tests,'long',bands,'bands',it,flush=True)
if __name__=='__main__':assert __debug__;sys.set_int_max_str_digits(0);run(int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4] if len(sys.argv)>4 else 'verify')
