"""Two nested lattice disjunctions: high classified depth forces exterior Euler, then allocate the actual emitter's p-units and the actual internal multiplicity. Only exact integer caps."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from Reserve256 import *
from Emitters import inside_euler

def caps(q,h,D):
    idx=h+1;out=[];subs=[o for o in divisors(q-1) if o>1 and o%2 and o-1<=B.bit_length() and (R0.bit_length()-1)*(o-1)<B.bit_length() and R0**(o-1)<=B];assert R0**(3*1093-1)>B
    for c in (1,2,3,4,6,8,10,16):
        for j in range(1,h):
            m=q**j;P=2*idx*m
            if P**(c+1)<=D:continue
            good=True
            for o in subs:
                for x in root_levels(q,o,j)[-1][-1]:
                    y=x+m*((1-x)*pow(m,-1,2*idx)%(2*idx)); k=D*pow(y,-c,P)%P
                    if y**c*k<=D:good=False;break
                if not good:break
            if good:break
        else:j=h
        out.append((c,j))
    return out

def run(h,f,inside_depth):
    P=1093 if h==256 else 398581;rr=((3,6),(P,h)) if h==256 else ((3,6),(1093,2),(P,h));fx,_,X,S,D,_=get_context(rr);c0=h-vp(S,P);V,E=price2(rr,P);a,b=V.numerator,V.denominator;assert all(root(D,k)**k!=D for k in range(2,200) if R0**k<=D) and R0**200>D
    caps0=caps(P,h,D);print('multiplicity caps',h,caps0,flush=True);L=json.loads((H/f'Linear-{h}-{f}-K18.json').read_bytes());out={};roles={};W=P**(h+1)
    for sj,rs in L.items():
        j=int(sj);y=P**j;rem=c0-j
        for i,d in rs:
            if h==256 and j==1:continue # SmallEuler.py exact check, or direct stronger f=6/4
            m=y*1093**i*3**d;Q=2*m-1
            if j<inside_depth and inside_euler(Q,m,D):out.setdefault(j,[]).append([i,d]);continue
            # q is exterior and has some emitter; get lower endpoint including cheap proof of compositeness.
            for k in range(1,1601,2):
                Q=2*k*m-1
                if Q>2 and gcd(k,3*1093*P*prod(BAN))==1 and all(Q==r or Q%r for r in SMALL) and (Q.bit_length()>=300 or pow(2,Q-1,Q)==1):break
            possible=[]
            for inner in (False,True):
                if inner and X*D*Q*Q*y>B*max(W,Q)*(W//y+4):continue
                for u in range(rem+1):
                    # real odd emitter output entails both q and P^u so r^e>2qP^u/3.
                    Y=P**u;K=X*Q;g=2*Q*Y; upper=D//R0 if inner else 1
                    if inner and u>=caps0[0][1]:break
                    if not inner and K*D*R0*g>3*B:break
                    if inner and K*D*g>3*B*upper:break
                    # whenever c<=cmax, exponent h>=max(order-1,c rounded even). If c=1, can recover a square root for free.
                    if inner and u>=caps0[1][1] and (K*D)**2*g>3*B**2:continue
                    # Price all other actual rows. Remaining reserve is D if r external, D/r^c if internal, r^c<=D/R0.
                    reserve=R0 if inner else D
                    if (2*a*Q*Q)**f*reserve>(3*b*B*y*y*Y)**f:continue
                    possible.append((inner,u));break
            if possible:out.setdefault(j,[]).append([i,d]);roles[j,i,d]=possible
    print('role structured',h,'cells',sum(map(len,out.values())),'depths',len(out),'range',min(out),max(out),flush=True);return out
if __name__=='__main__':assert __debug__;sys.set_int_max_str_digits(0);h,f,s=map(int,sys.argv[1:4]);v=json.loads(json.dumps(run(h,f,s)));path=H/f'Local-{h}-{f}-{s}.json';
if __name__=='__main__':
    if '--record' in sys.argv:path.write_text(json.dumps(v,separators=(',',':'))+'\n',encoding='utf8')
    else:assert v==json.loads(path.read_bytes())
