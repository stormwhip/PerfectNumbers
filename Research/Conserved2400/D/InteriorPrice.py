"""Full joint income: reserve block collateral from ordinary internal rows; never reserve Euler's c twice."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Summary import *
from Internal import rt

def proof(a,b,fd,K,dom):
    gs=banks(a,b);closed=set();Y=p**268*s**101
    # i>0 implies q not in A. If q lies in C we may (conservatively) relinquish the whole C reserve,
    # or precharge q^alpha and reserve C via a q^(1/fd) portion? q^c<=q^alpha, take loss q^(alpha/fd).
    # exterior bound stronger; in all cases X*D^(1/fd)*q^(alpha*(1-1/fd)) valid.
    inc=0
    for i,j in dom:
        m=p**i*s**j;Q=2*m-1;mod=4*m;u,v=268-i,101-j;U=1<<((getk(gs,u,v)+15)//16)
        # separate all q below T: no small fee unless q>T; tests monotonic at T.
        # dual V absorbed for alpha>=9 with q^[b*(4*(fd-1)/fd)] >=10^a, q>1e5.
        unit=(Y//m)**a*X**b;fixed=B**b*U
        def cutoff(z):
            # Round up B^b U / z before powering; this only increases each necessary q upper bound.
            DD=rt(D,fd);AA=rt(A,fd) # conservative integer collateral; at most one unit of root size lost
            # q^(5*(fd-1)/fd) >= q^4 * floor(q^(1/fd))^(fd-5) for fd>=5.
            qlo=root(Q,fd);lim1=root(fixed//(z*(DD*qlo**(fd-5))**b),4*b)
            lim2=root(fixed//(z*AA**b),5*b)
            return min(lim1,lim2)
        hi=cutoff(unit*(10**(K*b)));lo=hi if Q>10**8 else cutoff(unit)
        def over(q):return q>(hi if q>10**8 else lo)
        for b0 in range(2,403,4):
            q=b0*m-1
            if over(q):closed.add((i,j));inc+=int(b0!=2);break
            if gcd(b0//2,7*11*19*p*s)>1 or any(q!=d and q%d==0 for d in Transfer.SMALL):continue
            if pow(2,q-1,q)==1:break
    return closed,inc

def run():
    obj=json.loads((Path(__file__).resolve().parent/'High.json').read_bytes());dom=set(map(tuple,obj['remain']));c,x=proof(39,20,20,42,dom);print('additional vs 26946',len(c),'CRT',x,'remaining',len(dom-c),sorted(dom-c),flush=True)
    z={'a':39,'b':20,'fd':20,'K':42,'base':obj['closed'],'closed':obj['closed']+len(c),'remain':sorted(dom-c)}
    f=Path(__file__).resolve().parent/'Reserved.json'
    if '--record' in sys.argv:f.write_text(json.dumps(z,separators=(',',':'))+'\n',encoding='utf8')
    if '--verify' in sys.argv:assert json.loads(f.read_bytes())==json.loads(json.dumps(z))
if __name__=='__main__':assert __debug__;run()
