"""Scoped quadratic certificates for h66's remaining Phi13 reciprocal boxes."""
import argparse,gzip,json,os,subprocess,sys
from hashlib import sha256
from math import gcd,isqrt
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'D'))
from SmallDivisorPoly import divided_poly_certificate

GEOMETRY='3a19daaf290cb4d6e2812b20ece2c84782b4e97606d965c6e37f7fd97c805e2b'


def geometry():
    raw=(HERE/'H66Phi13Windows.json').read_bytes().replace(b'\r\n',b'\n')
    assert sha256(raw.replace(b'\n',b'\r\n')).hexdigest()==GEOMETRY
    z=json.loads(raw);assert len(z['windows'])==275
    return z


def bands(Z,w,ratio):
    ids,e,l,u,c,d,m=w
    assert 0<l<=u and 0<c<=d and (u-l)%m==(d-c)%m==0
    assert gcd(m,Z)==gcd(m,l)==1 and (Z-l*c)%m==0
    top=isqrt(Z);top+=top*top<Z
    for side,(a,b) in enumerate(((l,u),(c,d))):
        g=max(a,top);g+=(a-g)%m
        while g<=b:
            X=(min(b,ratio*g-1)-g)//m
            yield side,g,m,X
            g+=(X+1)*m


def encode(z,ratio):return [list(bands(z['Z'],w,ratio)) for w in z['windows']]


def discover(z,ratio,limit,*,degree=2,multiplicity=1):
    Z=z['Z'];bb=encode(z,ratio);commands=[];tags=[]
    for i,ls in enumerate(bb):
        for j,(_,g,m,X) in enumerate(ls):
            if not X:continue
            a=g*pow(m,-1,Z)%Z
            from math import comb
            n=degree+1
            # For i<m use Z^(m-i)*(x+a)^i; for i>=m use
            # x^(i-m)*(x+a)^m, preserving divisibility by every d^m.
            col=[]
            for power in range(n):
                j0=max(0,power-multiplicity);j1=min(power,multiplicity)
                col.append([0 if not j0<=k<=power else comb(j1,k-j0)*a**(power-k)*Z**max(0,multiplicity-power)*X**k for k in range(n)])
            matrix=';'.join(','.join(str(col[jj][ii]) for jj in range(n)) for ii in range(n))
            commands.append(f'B=[{matrix}];R=B*qflll(B); print(vector({n},j,vector({n},k,R[k,j])));')
            tags.append((i,j,g,m,X))
    print(json.dumps(dict(total=len(tags),ratio=ratio)),flush=True)
    inst='/mnt/e/PerfectNumbers/research-p19-i00009-frontier/Research/P19I00009/Continuation/C/.discovery/tools/usr'
    fn=['wsl','-d','Ubuntu','--','timeout','65s','env',f'LD_LIBRARY_PATH={inst}/lib/x86_64-linux-gnu',f'{inst}/bin/gp','-fq','-s','128M']
    if limit:tags=tags[:limit];commands=commands[:limit]
    p=subprocess.run(fn,input=('\n'.join(commands)+'\n').encode('ascii'),capture_output=True,timeout=70)
    assert p.returncode==0,(p.returncode,p.stderr[-200:]);lines=p.stdout.splitlines();assert len(lines)==len(tags)
    allcerts=[[None]*len(a) for a in bb];ratios=[]
    for (i,j,g,m,X),line in zip(tags,lines):
        candidate=[]
        for col in json.loads(line):
            assert all(v%X**k==0 for k,v in enumerate(col))
            candidate.append((sum(map(abs,col)),[v//X**k for k,v in enumerate(col)]))
        norm,f=min(candidate)
        if norm<g**multiplicity:allcerts[i][j]=f
        ratios.append(norm.bit_length()-(g**multiplicity).bit_length())
    print(json.dumps(dict(tested=len(tags),norm_wins=sum(x is not None for a in allcerts for x in a),differences=[min(ratios),max(ratios)])),flush=True)
    return dict(geometry=GEOMETRY,ratio=ratio,degree=degree,multiplicity=multiplicity,certs=allcerts)


def verify(z,p):
    assert p['geometry']==GEOMETRY
    Z=z['Z'];bb=encode(z,p['ratio']);assert len(bb)==len(p['certs'])
    unresolved=[];roots=0;values=0;band_cuts=0
    for i,(ls,fs) in enumerate(zip(bb,p['certs'])):
        assert len(ls)==len(fs)
        for j,((side,g,m,X),f) in enumerate(zip(ls,fs)):
            if not X:
                assert f is None
                ys=[0]
            elif f is None:unresolved.append((i,j));continue
            else:
                assert len(f)==p['degree']+1 and any(f) and all(type(v) is int for v in f)
                power=p['multiplicity'];assert 1<=power<=p['degree']<=6
                assert sum(abs(v)*X**k for k,v in enumerate(f))<g**power
                from math import comb
                degree=len(f)-1
                assert all(sum(f[k]*comb(k,i)*(-g)**(k-i)*m**(degree-k) for k in range(i,len(f)))%Z**(power-i)==0 for i in range(power))
                # No root modulo an auxiliary integer implies no integer root.
                def has_root(q):
                    fs=[v%q for v in f]
                    for a in range(q):
                        v=0
                        for x in reversed(fs):v=(v*a+x)%q
                        if v==0:return True
                    return False
                ys=[] if any(not has_root(q) for q in (2,3,5,7,11,13,17,19,23,29,31,37,41,43,47)) else divided_poly_certificate(f,power,Z,g,m,X)
            roots+=len(ys)
            for y in ys:
                d=g+m*y;assert d>0
                if Z%d==0:values+=1;unresolved.append((i,j))
            if (i,j) not in unresolved:band_cuts+=1
    return dict(geometry=GEOMETRY,classes=len(bb),band_count=sum(map(len,bb)),band_cuts=band_cuts,
                roots=roots,divisors=values,unresolved=len(unresolved),sample=unresolved[:10],closed=not unresolved)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--discover',action='store_true');ap.add_argument('--ratio',type=int,default=1000);ap.add_argument('--limit',type=int);ap.add_argument('--degree',type=int,default=2);ap.add_argument('--multiplicity',type=int,default=1);a=ap.parse_args()
    assert __debug__ and 2<=a.ratio<=1000000 and 1<=a.multiplicity<=a.degree<=6
    z=geometry();path=HERE/'H66Phi13Polys.json.gz'
    if a.discover:
        p=discover(z,a.ratio,a.limit,degree=a.degree,multiplicity=a.multiplicity)
        if not a.limit:
            (HERE/'H66Phi13Polys.draft.json.gz').write_bytes(gzip.compress((json.dumps(p,separators=(',',':'))+'\n').encode('ascii'),mtime=0))
    else:
        path=path if path.exists() else HERE/'H66Phi13Polys.draft.json.gz'
        p=json.loads(gzip.decompress(path.read_bytes()))
    result=verify(z,p);print(json.dumps(result),flush=True)
    if a.discover and not a.limit and result['closed']:
        path.write_bytes(gzip.compress((json.dumps(p,separators=(',',':'))+'\n').encode('ascii'),mtime=0))
