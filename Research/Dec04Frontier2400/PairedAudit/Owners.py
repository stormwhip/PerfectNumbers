"""Independent explicit minimum per compulsory owner and unique Euler slot."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from PairPrice import check,T,S,B,prod,vp,gcd,Fraction,isqrt
from Stock import ROOT,D,load_registry
import json
from functools import cache
@cache
def registries():return [load_registry(p) for p in [ROOT/'Registry.json',*sorted((ROOT/'LeadCells').glob('OwnerPrimes.json')),*sorted((ROOT/'LeadCells').glob('SplitPrimes*.json'))]]
def reg(p):return any(r(p) for r in registries())
def main(f,h,extra=(),add=()):
    parent={19:30,T:f,S[f]:h,**dict(add)};X=prod(p**e for p,e in parent.items());output=prod((q**(e+1)-1)//(q-1) for q,e in parent.items());s=output//(output&-output);d=s//gcd(s,X);free=B//(d*X);fixed=any(e%2 for e in parent.values())
    os={p for p in range(3,3001,2) if d%p==0 and all(p%u for u in range(2,isqrt(p)+1))}|{p for p in extra if d%p==0};assert all(reg(p) for p in os)
    if fixed and X*d*prod(p**(vp(d,p)%2) for p in os)>B:return dict(f=f,h=h,owners=len(os),closed=True,reason='parity topup')
    cost={}
    for p in os:
        e=vp(d,p);prepaid=p**e;power=prepaid;cost[p]=[None,None]
        while power<=free*prepaid:
            if not (e%2 and (fixed or p%4!=1 or e%4!=1)):
                out=(p*power-1)//(p-1)
                if all(vp(out*output,q)<=a for q,a in parent.items()):
                    rtn=T**vp(out,T)*S[f]**vp(out,S[f]);ratio=Fraction(power,rtn*rtn);old=cost[p][e%2];cost[p][e%2]=ratio if old is None else min(old,ratio)
            power*=p;e+=1
    base,refund,euhigh=check(f,h,os,detail=True,add=add)
    if any(c[0] is None for c in cost.values()):
        only=[] if fixed else [base*b*prod(x[0] for v,x in cost.items() if v!=p) for p,(_,b) in cost.items() if b is not None and all(x[0] is not None for v,x in cost.items() if v!=p)]
        return dict(f=f,h=h,owners=len(os),closed=all(x>B for x in only),reason='compelled Euler')
    plain=base*prod(a for a,_ in cost.values());options=[plain] if fixed else [plain/refund,plain/euhigh]+[plain*b/a for a,b in cost.values() if b is not None];m=min(options)
    if not fixed:
        # Divide the ordinary price by the worst *one* refund across Euler placements.
        # Exterior emitter after stripping Euler and emitter: residual charge loses at most
        # (3/2)M²H/q² times this emitter's prepaid net. H divides Y/M. Named/unnamed alternatives.
        zlist=[(r**(e+1)-1)//(r-1) for r,e in parent.items()];g=f-vp(output,T);k=h-vp(output,S[f]);Y=T**g*S[f]**k;loss=Fraction(1)
        for u in range(g+1):
            for v in range(k+1):
                M=T**u*S[f]**v;q=max(3,2*M-1);solo=Fraction(M*M,q)
                if solo<=loss:continue
                if any(((-z)%M or M)*q<=z for z in zlist):loss=max(loss,solo)
                if q<=free:
                    common=Fraction(3*M*(Y),2*q*q)
                    # Worst over each possible emitter owner (and the unnamed case), not their product.
                    loss=max(loss,*[min(solo,common*a) for a in [1,*[c[0] for c in cost.values()]]])
        options[0]=max(options[0],plain/loss);m=min(options)
    return dict(f=f,h=h,owners=len(os),floor=len(str(m.numerator//m.denominator))-1,closed=m>B)
if __name__=='__main__':
    if not sys.argv[1:]:
        for row in json.loads((ROOT/'LeadCells/OwnerCases.json').read_bytes()):
            hints=list(map(int,row['owners']));ans=main(row['f'],row['h'],hints);assert ans and ans['closed'] and ans['owners']==len(hints);print(ans,flush=True)
    for arg in sys.argv[1:]:
        nums=list(map(int,arg.split(':')));print(main(*nums[:2],nums[2:]),flush=True)
