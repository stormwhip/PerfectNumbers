"""Exact cheap direct/reciprocal residue scans for the h48 ordinary emitter block."""
from fractions import Fraction
from functools import cache
from itertools import product
from math import gcd, prod
from pathlib import Path
import json
import sys

C=Path(__file__).resolve().parent
sys.path.insert(0,str(C))
import Exterior48Reserve as V
from Emitter48Plan import CELLS, verified_roughness, root
from PairedPrice import lift

LIMIT=2_000

def intersect(a,m,b,n):
    assert gcd(m,n)==1
    return a+m*((b-a)*pow(m,-1,n)%n)

@cache
def residues(target,order,weight):
    return lift(target,order,weight)

@cache
def phi(d):return sum(gcd(t,d)==1 for t in range(1,d))

def size(a,b,m,x):
    first=a+(x-a)%m
    return first,max(0,(b-first)//m+1)

def run(*, upgrade=False):
    rough=verified_roughness()
    X,D,_,g,k,owners,_,columns=V.data(); Z,one,U=V.blocks(owners,D); B=V.R.B
    assert Z%19 and gcd(Z,38*V.T*V.S)==1
    E=prod(min(a[1] for a in rows) for rows in columns.values())
    budget=B//(X*(D//Z)*E*10000000001)
    upgrade_budget=B//(X*D*E*10000000001)
    raw=Fraction(X*V.T**(2*g)*V.S**(2*k)*prod(owners.values()),V.losses(V.T,V.S,g,k,B//X,tuple(set(V.FIX)|set(owners)),False)[0])
    reg=V.R.load_registry(V.R.HERE/'Registry.json')
    assert reg(V.T) and reg(V.S) and V.R.C.sigma(19,30)==V.T
    old=json.loads((C/'Exterior48ReserveReceipt.json').read_bytes())['with_parity']
    receipt=json.loads((C/'Exterior48Cyclo10BReceipt.json').read_bytes())
    assert receipt['parity']==[10000000001,1,10000000001]
    assert old['named_coordinates']==receipt['named_coordinates']==0
    W=V.cols(receipt); parent=V.cols(old)
    assert len(W)==14 and CELLS<=W.keys()<=parent.keys()
    assert all(parent[c][0]<=a<=b<=parent[c][1] and a%2==b%2==1 for c,(a,b) in W.items())
    outs=[]
    for j,v in sorted(CELLS):
        M=V.T**j*V.S**v; a,b=W[j,v]; q0=2*M*a-1
        Hmin=Fraction(2*q0*q0)*raw/(3*B*M*M); Hmax=(3*budget-1)//(2*q0*q0)
        qcap=budget//q0
        assert min(q0,V.T,V.S)>qcap.bit_length()+2
        counters=[0]*6; orders=set(); hard={}; witness=set(); closed={}
        for e in range(2,qcap.bit_length()+1,2):
            if rough**e>qcap:break
            ds=[d for d in range(3,e+2,2) if (e+1)%d==0]
            td=[d for d in ds if (V.T-1)%d==0]; sd=[d for d in ds if (V.S-1)%d==0]
            high=root(qcap,e)
            qorders=[]
            for d in ds:
                if gcd(M,d)!=1 or (high+1)**phi(d)<q0:continue
                m=a+(pow(M,-1,d)-a)%d
                if m%2==0:m+=d
                if m<=b:qorders.append(d)
            if not qorders:continue
            for i,u in product(range(g-j+1),range(k-v+1)):
                P,Q=V.T**i,V.S**u; H=P*Q
                if not Hmin<=H<=Hmax:continue
                low=max(rough,root((2*q0*H)//3,e)+1)
                hi=high
                if low>hi:continue
                cmax=0; power=low
                while cmax<e and power<=Z:
                    cmax+=1; power*=low
                if upgrade and cmax<e:
                    hi=min(hi,root(upgrade_budget//q0,e-cmax))
                if low>hi:continue
                shape=(e,i,u)
                # T- and S-adic roots give exact allowed classes modulo H;
                # modulus 38 is coprime to H and all classes are invertible.
                mod=38*H
                for dx,dy in product(td if i else (0,),sd if u else (0,)):
                    remaining=[]
                    for d in qorders:
                        charges={d:q0}
                        if dx:charges[dx]=charges.get(dx,1)*P
                        if dy:charges[dy]=charges.get(dy,1)*Q
                        if all(t<=(hi+1)**phi(z) for z,t in charges.items()):remaining.append(d)
                    if not remaining:continue
                    xs=residues(V.T,dx,i) if i else (0,)
                    ys=residues(V.S,dy,u) if u else (0,)
                    for x,y in product(xs,ys):
                        x=intersect(intersect(x,P,y,Q),H,1,38)
                        d0,n0=size(low,hi,mod,x)
                        z0,n1=size((Z+hi-1)//hi,Z//low,mod,Z*pow(x,-1,mod)%mod)
                        nn=min(n0,n1); counters[0]+=1
                        if not nn:counters[1]+=1;continue
                        if nn>LIMIT:
                            hard[shape]=max(nn,hard.get(shape,0)); orders.update(remaining);counters[2]+=1
                            continue
                        direct=n0<=n1
                        counters[3+int(not direct)]+=nn
                        for f in range(d0 if direct else z0,(d0 if direct else z0)+nn*mod,mod):
                            if Z%f:continue
                            r=f if direct else Z//f
                            assert low<=r<=hi and r%mod==x
                            output=V.R.C.sigma(r,e)
                            if V.R.C.valuation(output,V.T)!=i or V.R.C.valuation(output,V.S)!=u:continue
                            witness.add((e,i,u,str(r))); orders.update(remaining);counters[5]+=1
                if shape not in hard:closed[shape]=True
        mask=sorted(d for d in orders if all(d%c for c in orders if c<d))
        outs.append(dict(cell=[j,v],counters=counters,remaining_shapes=[[*h,str(n)] for h,n in sorted(hard.items())],
                         witness=sorted(witness), mask=mask, resolved_shapes=len(closed)))
    return outs

if __name__=='__main__':
    assert __debug__
    upgrade='--upgrade' in sys.argv
    z=run(upgrade=upgrade)
    if '--check' in sys.argv:
        expected='Emitter48ReciprocalUpgradeReceipt.json' if upgrade else 'Emitter48ReciprocalReceipt.json'
        assert json.loads(json.dumps(z))==json.loads((C/expected).read_bytes())
        assert all(not r['remaining_shapes'] and not r['witness'] and not r['mask'] for r in z)
    print(json.dumps(z,indent=2))
