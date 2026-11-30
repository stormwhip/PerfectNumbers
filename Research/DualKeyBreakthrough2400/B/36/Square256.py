"""Ordinary emitter + mandatory-block sum congruence: price its EXACT square/source index for a finite Euler representative cap."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Reserve256 import *
from Emitters import inside_euler

def gates(h,f,dk):
    P=1093 if h==256 else 398581;rr=((3,6),(P,h)) if h==256 else ((3,6),(1093,2),(P,h));fx,_,X,S,D,_=get_context(rr);V,E=price2(rr,P);a,b=V.numerator,V.denominator;Y=P**h;n=P**(h+1);cc=h-vp(S,P);base=json.loads((H/f'Local-{h}-{f}-{dk}.json').read_bytes());out={};nnew=0
    for sj,arr in base.items():
        j=int(sj);y=P**j;u=y*y
        # both cases: q positive prime outside D, some emission source r^s has q | sigma(r^s), so r^s>2q/3. With t=v_P(sigma(r^s)), q and P^t are coprime. h>=2 even.
        for i,d3 in arr:
            m=y*1093**i*3**d3;Q=2*m-1
            if j<dk and inside_euler(Q,m,D):out.setdefault(j,[]).append([i,d3]);continue
            def exists(q):
                for ins in (False,True):
                    if ins and X*D*q*q*y>B*max(n,q)*(n//y+4):continue
                    # strongest possible true multiplicity saved by overlap, overestimating adds no coverage.
                    Z=D//R0 if ins else 1;O=1 if ins else R0
                    den=X*D*O*q*2*q;lim=B*3*Z//den
                    for v in range(cc-j+1):
                        z=P**v
                        if z>lim:break
                        # real r^s has two independent obligations: divides q from a cyclotomic order, and carries v units of target. Additionally r^s sigma(r^s) itself divides N outside shared prefixes.
                        # remove emitter and target factors from its sigma; sum of three actual fixed outputs already charged as D, and Euler's q+1 gives separately (q+1)/2/(3^d3 P^j1093^i). For a lower cap use the 1 contribution.
                        # If emitter inside D, X*q*D/r^c combines with r^s*sig(r^s)/(q*P^v*3^6*1093^i_max); if exterior none of its own prime has yet been bought. Divide by q since it has already been charged, all sigma rows contribute multiplicatively to recipient valuations.
                        Bfix=(3**6)*(1093**(1 if h!=256 else 0)); upperNumer=B*Bfix*z*Z
                        if X*D*(2*q*z)**2>9*upperNumer:continue
                        if 2*a*q*q>3*b*B*u*z:continue
                        return True
                return False
            for k in range(1,45,2):
                q=2*k*m-1
                if q>5 and gcd(k,3*1093*P*prod(BAN))==1 and all(q%z for z in SMALL):break
            if exists(q):out.setdefault(j,[]).append([i,d3])
            else:nnew+=1
    print('emitter output',h,'new',nnew,'left',sum(map(len,out.values())),flush=True);return out
if __name__=='__main__':assert __debug__;sys.set_int_max_str_digits(0);h,f,d=map(int,sys.argv[1:4]);run=json.loads(json.dumps(gates(h,f,d)));path=H/f'Square-{h}.json';
if __name__=='__main__':
    if '--record' in sys.argv:path.write_text(json.dumps(run,separators=(',',':'))+'\n',encoding='utf8')
    else:assert run==json.loads(path.read_bytes())
