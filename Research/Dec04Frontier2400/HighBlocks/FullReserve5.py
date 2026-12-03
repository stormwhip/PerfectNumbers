"""All ordinary rows internal to A or C have the one-fifth reserve. Run at normal assertion level."""
import sys,json,gzip
from pathlib import Path
from math import gcd
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from FullReserve7 import A,C,P,S,R,lifted,crt,iroot,boundary,verify_high_inequalities
from PowerDivisor import verify,controls

def run(f=5):
    assert __debug__ and f==5;controls();verify_high_inequalities()
    for K,theta,h0 in ((31,0,4),(62,2,8),(31**2,1,4),(2*31**2,3,14)):
        diff=20*(f-1)*h0-39*f*theta;assert diff>0 and R**diff>K**(39*f)
    totals=[]
    for ell,Z,bb in ((103,C,26),(269,A,29)):
        packets={};seen=set();cells=nwin=direct=0
        for ell1,c,a,b,u,pr in json.loads(gzip.decompress((H/f'FullReserve5-{ell}.json.gz').read_bytes())):
            assert ell==ell1 and (c,a,b,int(u)) not in packets;packets[c,a,b,int(u)]=pr
        for a in range(269):
            pp=P**a
            for b in range(bb+1):
                ss=S**b;m=pp*ss;M=2*ell*m
                if m==1 or (a and b and 10000*M**3>Z):continue
                for c in (1,2):
                    lo=max(R,boundary(m,20*(16-c),312)+1);hi=min(iroot(Z//R,c),boundary(m,20*(2*f-c),39*f))
                    if lo>hi:continue
                    for x in lifted(P,3,a) if a else (0,):
                        for y in lifted(S,3,b) if b else (0,):
                            u=crt(1,2*ell,crt(x,pp,y,ss),m);l=lo+(u-lo)%M
                            if l>hi:continue
                            cells+=1;v=Z*pow(u,-c,M)%M;k0=(Z+hi**c-1)//hi**c;k0+=(v-k0)%M;k1=Z//l**c;nd=(hi-l)//M+1;nk=max(0,(k1-k0)//M+1)
                            if min(nd,nk)<=300000:
                                direct+=min(nd,nk)
                                if nd<=nk:assert all(Z%r**c!=0 for r in range(l,hi+1,M))
                                else:
                                    for k in range(k0,k1+1,M):
                                        if Z%k==0:
                                            r=iroot(Z//k,c);assert r**c*k!=Z or r%M!=u or not l<=r<=hi
                                continue
                            key=c,a,b,u;assert key not in seen;seen.add(key);ix=(l-u)//M;end=(hi-u)//M
                            for top,p in packets[key]:
                                assert ix<=top<=end and not verify(Z,M,u,ix,top,c,p);ix=top+1;nwin+=1
                            assert ix==end+1
        assert seen==packets.keys();totals.append(dict(block=ell,total=cells,hard=len(seen),windows=nwin,direct=direct));print(totals[-1],flush=True)
    return totals
if __name__=='__main__':run()
