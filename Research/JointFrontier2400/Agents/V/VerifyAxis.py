"""Independent axis audit from order-3 subgroups of prime-power units."""
from math import gcd
B=10**2400;X=31**268*3229**102;A=((31**269-1)//30)//3229;C=(3229**103-1)//3228;L=X*A*C

def roots(z,k):
    t=z**k
    # all roots of Phi_3 and Phi_6 by sign of the two nontrivial cube roots.
    phi=(t//z)*(z-1)
    b=2
    while pow(b,phi//3,z)==1:b+=1
    u=pow(b,phi//3,t);us={u,u*u%t};assert len(us)==2 and 1 not in us and pow(u,3,t)==1
    return t,{r for x in us for r in (x,-x%t)}

def run(p,z,start,end,cap):
    seed=[roots(z,k) for k in range(1,cap+1)]; good=[];old=[]
    for e in range(start, end+1):
        m=p**e;a=2*m-1
        if L*a**9<=B and L*a**18<=20*B*m*z**cap:continue
        if L*a**10>2*B*m*(a*a+a+1):old.append(e)
        if e in old:continue
        feasible=False
        for t,rs in [(1,{0})]+seed:
            for r in rs:
                # direct CRT for q=1 mod 4 and q=-1 mod m, q=r mod t.
                q=(a+4*m*((r-a)*pow(4*m,-1,t)%t))
                while q**10*L<=2*B*m*t:
                    if pow(2,q-1,q)==1:feasible=True;break
                    q+=4*m*t
                if feasible:break
            if feasible:break
        if not feasible:good.append(e)
    print(p,'old',min(old),max(old),len(old),'new',good)
    return good
if __name__=='__main__':
    assert gcd(X,A*C)==gcd(A,C)==1
    a=run(31,3229,64,268,101);b=run(3229,31,30,101,268);assert len(a)+len(b)==27
