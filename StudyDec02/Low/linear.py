"""Discovery diagnostic for linear Euler. Guaranteed non-supplier forest mass only."""
import sys,json,math,argparse
from pathlib import Path
from functools import cache
H=Path(__file__).resolve().parent;R=H.parents[1];sys.path.insert(0,str(R/'StudyDec02/Main18'));import Joint as J
V=J.V;V.bind(R);T,Z=J.T,J.Z
ap=argparse.ArgumentParser();ap.add_argument('seed',type=Path);a=ap.parse_args();d=json.loads(a.seed.read_bytes());c=d['cert'];rs=d['rows'];X,D,_,bad,conf=V.state(rs);assert not conf;st=V.C.State(rs);orders={p:J.E.all_orders(fac,False)[1] for p,fac in J.facs.items()};
@cache
def ns(z):return all(all(pow(z,h,p)!=1 for h in os) for p,os in orders.items()) and z not in (T,Z)
kids={};
for z,p in c['owners']:kids.setdefault(p,[]).append(z)
@cache
def mass(z,h,cut):
    if not ns(z) or (z==cut):return 1
    best=V.B+1
    for k in range(h+h%2,5100,2):
        w=z**k
        if w>=best:return best
        if not st.possible(z,k,h):continue
        sig=V.sigma(z,k);best=min(best,w*math.prod(mass(q,V.value(sig,q),cut) for q in kids.get(z,()) if sig%q==0))
    return min(best,z**5100)
# Only an *exterior* linear Euler prime is considered here. Do not certify an inner position implicitly.
M=math.prod(mass(z,V.value(D,z),0) for z in c['roots']);print('explicit ordinary non-supplier floor',V.floor10(M));base_dt=30-V.value(math.prod(V.sigma(p,k) for p,k in rs),T);base_dz=22-V.value(math.prod(V.sigma(p,k) for p,k in rs),Z);print('debt',base_dt,base_dz)
# Outside Euler -> every node ordinary; price all via non-supplier bound, or full ordinary forest with an Euler prime outside its compulsory product.
ff=V.C.Forest(st,c['roots'],c['owners'],c['head']);W=ff.base*math.prod(ff.node(z,h,0) for z,h in ff.c.items());out=[]
for i in range(base_dt+1):
 for j in range(base_dz+1):
    m=T**i*Z**j;Q=max(5,2*m-1);L=X*Q*T**(2*(base_dt-i))*Z**(28*(base_dz-j))*M
    # W also charges unlabelled divisor-sum outputs. Exterior to D and vertices alone
    # does NOT rule out overlap with those outputs, so never multiply W by Q.
    w=max(L,W)
    if w<=V.B:out.append([i,j,V.floor10(w)])
print('exterior-scout open points',len(out),out)
