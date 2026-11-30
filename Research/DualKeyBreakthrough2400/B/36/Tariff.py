"""Hybrid 2-price / exact compulsory-block fraction via per-window divisor or quotient polynomial certificate."""
import sys,json,gzip,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from Reserve256 import *
sys.path.insert(0,str(R/'UnifiedEvening2400/Lattice/SmallKeys'));import Powers

idx=257;cap=255

def check(f,mode):
    step=2*idx
    assert f>=2 and D==sig(p,idx-1) and gcd(step*p*(p-1),D)==1 and prime(idx) and gcd(D,X)==1
    assert all(D%z for z in range(step+1,R0,step)) and pow(2,D-1,D)!=1
    assert R0**200>D and all(root(D,k)**k!=D for k in range(2,200) if R0**k<=D)
    # Avoid materializing astronomic powers for p=398581: 5^n >= 2^n.
    assert p**2-1>B.bit_length() and (p-1)*(f-1)>=2*f*p.bit_length()
    isgen=mode=='gen';fast=mode=='scan';filename=H/f'Tariff{f}.json.gz';witness=[] if isgen or fast else json.load(gzip.open(filename));ix=0;counts={'base':0,'co':0,'bands':0};maxdigits=0;examples=[]
    if isgen:
        sys.path[:0]=[str(H.parent/'Tools/py'),str(R/'Conserved2400/Lead')];from LatticeGen import find
    for c in (1,2):
        df=(2 if c==1 else 1)*f
        for o in divisors(p-1):
            if o<2 or o%4==0:continue
            h=5 if o==2 else o-1
            assert (o*(p-1)-(4 if o==2 else 0))*(df-1)>=2*df*p.bit_length()
            if (R0.bit_length()-1)*(h*(df-1)) >= (cap*2*df)*p.bit_length() or R0**(h*(df-1))>=p**(cap*2*df):continue
            hi0=root(D//R0,c)
            # Roots beyond max j per elementary CRT may all lie above hi0. Check sequentially.
            # All roots at the next depth lie over one current root. Generate in batches to avoid large unnecessary prime-order tables.
            dep=min(cap,max(1,4+2*(hi0.bit_length()//max(1,p.bit_length()-1))))
            if dep<cap:
                lev=root_levels(p,o,dep)[-1];assert all(z>hi0 for z in lev[-1])
            for j,m,rr in root_levels(p,o,dep):
                per=step*m; ll=[r+m*((1-r)*pow(m,-1,step)%step) for r in rr];ll=[R0+(x-R0)%per for x in ll]
                if min(ll)>hi0:break
                power=h*(df-1);num=2*df
                if (min(ll).bit_length()-1)*power>=m.bit_length()*num:continue
                if min(ll)**power>=m**num:continue
                g=gcd(num,power); hi=min(hi0,root(m**(num//g)-1,power//g));
                for lo in ll:
                    if lo>hi:continue
                    k=max((D+hi**c-1)//hi**c,R0);hiK=D//lo**c;k+=(D*pow(lo,-c,per)-k)%per
                    n=(hi-lo)//per+1;nk=max(0,(hiK-k)//per+1)
                    if min(n,nk)<=3000:
                        if n<=nk:
                            counts['base']+=n
                            if not fast:
                                for z in range(lo,hi+1,per):assert D%z**c
                        else:
                            counts['co']+=nk
                            if not fast:
                                for u in range(k,hiK+1,per):
                                    if D%u==0:
                                        z=root(D//u,c);assert z**c*u!=D or z%per!=lo%per or not lo<=z<=hi
                        continue
                    if fast:
                        counts['bands']+=1;maxdigits=max(maxdigits,len(str(min(n,nk))));examples.append((c,o,j,len(str(n)),len(str(nk))));continue
                    # Round bands; the zero test validates polynomials on every integer in each interval.
                    z=lo
                    while z<=hi:
                        if isgen:
                            top=min(hi,z<<20)
                            for _ in range(14):
                                try:w=find(D,c,per,lo%per,z,top);break
                                except ValueError:top=root(top*z,2)
                            else:raise ValueError(('unable',c,o,j,len(str(per)),len(str(z)),len(str(top))))
                            witness.append([top,w])
                        else:top,w=witness[ix]
                        ix+=1;assert z<=top<=hi;Powers.verify(D,c,per,lo%per,z,top,w);counts['bands']+=1;z=top+1+(lo-top-1)%per
        print(c,counts,'max digits',maxdigits,'examples',examples[:5],flush=True)
    if fast:return
    assert ix==len(witness)
    if isgen:filename.write_bytes(gzip.compress(json.dumps(witness,separators=(',',':')).encode(),mtime=0))
    V,E=price2(rows,p)
    if idx==257:assert V**f*D>B**f
    print('reserve',idx,f,'high Euler closed?',V**f*D>B**f,'floor',floor10(V*root(D,f)),flush=True)
if __name__=='__main__':assert __debug__;sys.set_int_max_str_digits(0);check(int(sys.argv[1]),sys.argv[2] if len(sys.argv)>2 else 'verify')
