"""All actual ordinary internal rows have 1/7 reserve, including high-return squares.
No probable primes, heuristic LLL guarantees or high-candidate stopping are acceptance conditions.
"""
from pathlib import Path
from functools import cache
from math import gcd,isqrt
import sys,json,gzip
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from VerifyMixedReserve import A,C,P,S,R,crt,lifted,verify_squares,verify_high_inequalities
sys.path.insert(0,str(H.parents[1]/'CHGN2400'));from Verify import verify_window
@cache
def iroot(n,e):
    if e==1:return n
    if e==2:return isqrt(n)
    u=1<<((n.bit_length()+e-1)//e)
    while True:
        v=((e-1)*u+n//u**(e-1))//e
        if v>=u:return u
        u=v
@cache
def boundary(m,E,G):
    g=gcd(E,G);return iroot(m**(G//g)-1,E//g)

def check():
    assert __debug__;small=verify_squares();verify_high_inequalities();assert small['intervals']==2591
    packets={};used=set();ranges=0;divs=0;wins=0
    for ell in (269,103):
        data=json.loads(gzip.decompress((H/f'FullReserve7-{ell}.json.gz').read_bytes()));
        for e,c,a,b,r,rows in data:
            key=e,c,a,b,int(r);assert e==ell and key not in packets;packets[key]=rows
    for a in range(269):
        p=P**a
        for b in range(102):
            s=S**b;m=p*s
            # Deliberately weaker than the two established block-specific cubic/CHGN bounds. Only square rows are considered here.
            if m<=10**54 or b>29 or (a and b and 10000*(206*m)**3>max(A,C)):continue
            for c in (1,2):
                hi0=boundary(m,20*(14-c),273);old=boundary(m,20*(16-c),312)
                for Z,ell in ((A,269),(C,103)):
                    hi=min(iroot(Z//R,c),hi0);lo=max(R,old+1)
                    if lo>hi:continue
                    M=2*ell*m
                    for x in lifted(P,3,a) if a else (0,):
                        for y in lifted(S,3,b) if b else (0,):
                            u=crt(1,2*ell,crt(x,p,y,s),m);start=lo+(u-lo)%M
                            if start>hi:continue
                            ranges+=1;v=Z*pow(u,-1,M)%M;w=Z*pow(u,-c,M)%M
                            kl=(Z+hi-1)//hi;kl+=(v-kl)%M;kh=Z//start
                            dl=(Z+hi**c-1)//hi**c;dl+=(w-dl)%M;dh=Z//start**c
                            counts=((hi-start)//M+1,max(0,(kh-kl)//M+1),max(0,(dh-dl)//M+1));cut=min(counts);key=ell,c,a,b,u
                            if cut>500000:
                                assert key not in used;used.add(key);idx=(start-u)//M;end=(hi-u)//M
                                for stop,proof in packets[key]:
                                    assert idx<=stop<=end and not verify_window(Z,M,u,idx,stop,proof);idx=stop+1;wins+=1
                                assert idx==end+1
                            else:
                                divs+=cut;i=counts.index(cut)
                                if i==0:assert all(Z%r**c for r in range(start,hi+1,M))
                                elif i==1:
                                    for k in range(kl,kh+1,M):
                                        if Z%k==0:
                                            r=Z//k;assert r%M!=u or Z%r**c
                                else:
                                    for k in range(dl,dh+1,M):
                                        if Z%k==0:
                                            r=iroot(Z//k,c);assert r**c*k!=Z or r%M!=u or not start<=r<=hi
    assert used==packets.keys() and len(used)==7190 and ranges==20457
    return dict(small=small,new=ranges,lattice=len(used),short_divisions=divs,windows=wins)
if __name__=='__main__':print(json.dumps(check()),flush=True)
