"""Exact gap geometry, approximate LLL workload; always diagnostic only."""
from collections import Counter
from math import gcd,isqrt,log2
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Scan import A,R,V,scan
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'NeighborScreen'))
from Nonlinear import admissible,nonlinear


class Gather(A.Neighbors):
    def __init__(self):
        super().__init__(collect=True,reuse_186=True)
        archive=A.HERE/'H184.json.gz'
        A.need(A.sha256(archive.read_bytes()).hexdigest()==A.DIGESTS[184][1],'h184 archive digest')
        for key,proof in A.parse_new(archive).items():
            if key in self.prior:continue
            self.prior[key]=proof;self.origins[key]=184;self.index[key[:3]].append(key)
        for bands in self.index.values():bands.sort(key=lambda key:key[3:])
        self.foreign=[]

    def scan(self,z,m,r,a,b,*,limit):
        if z!=A.Z11 and b-a+1>limit:
            n=b-a+1
            if n<=5000:
                self.total_direct+=n
                yield from (d for x in range(a,b+1) if z%(d:=r+m*x)==0)
            else:
                self.foreign.append((z,m,r,a,b))
            return
        yield from super().scan(z,m,r,a,b,limit=limit)


def geometry(h,fval):
    st,ar,env,blocks,H,U,premium,factors=scan(h,fval=fval,context=True)
    nlg=[];nl=nonlinear(env,23,9,9,orders=admissible(blocks,st.exact),collect=nlg)
    t=Gather(); orders=admissible(blocks,st.exact)
    rb,o=env['rebate'],env['exterior_rebate'];f=9
    K=H**f*ar.d**(f-1)*rb.numerator*o.numerator**f//(rb.denominator*o.denominator**f)
    m=23**env['g']; ext=[];lattice=0;probes=0;hits=[]
    for j in range(env['g'],-1,-1):
        if not K:break
        M,d,deep=4*m,2*m-1,46*m-1;lower=max(5,d);W0=m//gcd(m,U)
        upper=min(ar.d,R.iroot(K,f-1),2*H*U-1)
        ext_cap=min(H//premium,H//W0,(isqrt(1+8*H*U)-1)//2,R.iroot(K,f))
        _,count=R._progression(lower,ext_cap,d,M)
        if count:ext.append((j,count))
        if W0<=H:
            for block in blocks:
                hi=min(upper,block)
                if hi<lower:continue
                q,n=R._progression(lower,hi,d,M)
                c,k=R._progression(A.ceildiv(block,hi),block//lower,block*pow(d,-1,M)%M,M)
                if min(n,k)<=500:
                    probes+=min(n,k)
                    parts=(a for a in range(q,q+n*M,M) if not block%a) if n<=k else (block//a for a in range(c,c+k*M,M) if not block%a)
                else:
                    lattice+=1
                    parts=t.divisors(block,M,d,lower,hi,orders.get(block,0))
                for a in parts:
                    if lower<=a<=hi and a%M==d and a%(M*23)!=deep:
                        hits.append((j,a.bit_length(),block.bit_length()))
        K//=23**81;m//=23
    return nl,nlg,t,ext,lattice,probes,hits


def estimate(key, max_dim=16, cap=4096):
    z,m,r,a,b=key
    log_z=log2(z)
    stack=[(a,b)];hist=Counter()
    while stack and sum(hist.values())<cap:
        lo,hi=stack.pop();X=max(1,hi-(lo+hi)//2)
        log_q=log2(r+m*lo);log_X=log2(X)
        if hi-lo<16:hist[0]+=1;continue
        dim=next((h for h in range(3,max_dim+1) if any(h*k*log_q>h*(log2(h)+(h+2)//4)+log_z*(k*(k+1)//2)+log_X*(h*(h-1)//2) for k in range(1,h))),None)
        if dim:hist[dim]+=1;continue
        a,b=(m*lo+r).bit_length(),(m*hi+r).bit_length();mid=(lo+hi)//2
        if b-a>=6:mid=min(hi-1,max(lo,((1<<((a+b)//2))-1-r)//m))
        stack.extend(((mid+1,hi),(lo,mid)))
    return hist,bool(stack)


def main():
    sys.set_int_max_str_digits(0)
    for fval,h in (tuple(map(int,x.split(':'))) for x in sys.argv[1:] or ['12:218','12:216','10:232']):
        nl,nlg,t,ext,calls,probes,hits=geometry(h,fval)
        print(fval,h,'nonlinear',dict(nl),'open',len(nlg),'exterior raw terms',sum(n for _,n in ext),'calls',calls,
              'probes',probes+t.total_direct,'hits',hits,'inherited',Counter(t.origins[k] for k in t.reused_208),flush=True)
        for name,gs in (('nonlinear',[x[:5] for x in nlg]),('linear 桅11',t.gaps),('linear other',t.foreign)):
            widths=[(u-a+1).bit_length() for _,_,_,a,u in gs]
            estimates=[estimate(g,cap=512) for g in gs]
            c=Counter()
            for hist,_ in estimates:c.update(hist)
            print(fval,h,name,'gaps',len(gs),'width max',max(widths,default=0),'forecast',sum(c.values()),
                  'capped',sum(flag for _,flag in estimates),'hist',dict(c),flush=True)


if __name__=='__main__':main()
