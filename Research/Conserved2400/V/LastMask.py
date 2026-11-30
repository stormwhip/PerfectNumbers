"""Independent net-free ancestry-aware forest for final 2,30 truth masks. Exact integer micro-fractions rounded only down at the recursion boundary."""
from FinalPair import *
from fractions import Fraction as F

def run(required,absent,head):
    rows={p:486,s:2,t:30};X=prod(z**h for z,h in rows.items());S=prod(sig(z,h) for z,h in rows.items());D=strip(S,prod(rows));caps={z:h-val(S,z) for z,h in rows.items()};T=s
    vs,edges,cert=emitgraph(23,'special');bad={19}|set(absent);assert not bad&(set(rows)|set(required));free=set(vs)-bad-set(rows);roots=sorted({z for z in free if D%z==0}|set(required));seen=set(roots);q=roots[:];adj={};kids={}
    for a,b in edges:
        if a in free and b in free:adj.setdefault(b,[]).append(a)
    for z in q:
        assert cert(z) and (z%4!=1 or (z+1)%T)
        for a in adj.get(z,[]):
            if a not in seen:q.append(a);seen.add(a);kids.setdefault(z,[]).append(a)
    pool=prod(rows)*prod(seen);base=X*strip(S,pool);mins={z:max(1,val(D,z)) for z in roots};init=F(S,X)
    @cache
    def ab(z,h):return F(sig(z,h),z**h)
    for z,h in mins.items():init*=ab(z,h+h%2)
    @cache
    def pay(z,h,prior,dep):
        f=h+h%2;best=B+1;rest=prior/ab(z,f)
        for _ in range(head):
            n=z**f
            if n>=best:break
            y=sig(z,f)
            if gcd(y,prod(bad)*s)==1 and val(y,p)<=caps[p] and val(y,t)<=caps[t]:
                ch=[(a,val(y,a)) for a in kids.get(z,[]) if y%a==0];now=rest*ab(z,f)*prod(ab(a,m+m%2) for a,m in ch)
                if now<=2:
                    w=n*strip(y,pool);nextprior=F((now.numerator*1000000)//now.denominator,1000000) if dep else now
                    for a,m in ch:
                        if w>=best:break
                        w*=pay(a,m,nextprior,dep+1)
                    best=min(best,w)
            f+=2
        return min(best,z**f)
    v=base*prod(pay(z,h,init,0) for z,h in mins.items());print('support +/-',required,absent,'floor',len(str(v))-1,flush=True);assert v>B
if __name__=='__main__':
    assert __debug__;sys.set_int_max_str_digits(0);mode=int(sys.argv[1]);
    if mode==9:
        run([3,13,31],[5,11],128);run([3,13],[5,11,31,127],128);run([3,13,127],[5,11,31],128)
    else:
        pres=[3] if mode==1 else [3,11];no=[5,11,13] if mode==1 else [5,13];head=96 if mode==1 else 64
        run(pres,no+[31],head);run(pres+[31],no,head)
