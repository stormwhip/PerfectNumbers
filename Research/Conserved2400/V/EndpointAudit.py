"""Re-run B's abundance-DP, independently replace Decimal.ln with rigorous integer enclosures.
Shared DP, independently audited accounting; no Decimal or double needed for any price.
"""
from pathlib import Path
from functools import cache
import sys
H=Path(__file__).resolve().parent.parent/'B';sys.path.insert(0,str(H));import AbEndpoint as E
S=1<<80

def atanh_ratio(a,b):
    # enclose 2*atanh(a/b)=2 sum x^(2j+1)/(2j+1), 0<=x<=1/3.
    x=S*a//b;y=x+(S*a%b!=0);v=x;w=y;d=0;e=0
    for j in range(28):
        n=2*j+1;d+=v//n;e+=(w+n-1)//n
        v=v*x*x//S**2;w=(w*y*y+S**2-1)//S**2
    # remaining sum <= next whole power/(1-x^2), after division by 57 only smaller.
    return 2*d,2*e+3*w
LN2=atanh_ratio(1,3)
@cache
def down(n):
    b=n.bit_length()-1;t=1<<b;l,u=atanh_ratio(n-t,n+t);lo=(b*LN2[0]+l)*10**6//S;hi=((b*LN2[1]+u)*10**6+S-1)//S
    assert lo<=hi<=lo+2;return lo

def main():
    E.lo=down;E.hi=lambda n:down(n)+2
    cases={0:(1600,'merge',0),1:(1600,'merge',0),2:(1600,'all',0),3:(1600,'all',0),5:(1600,'all',0),6:(1600,'all',0),7:(3600,'merge',200),10:(3600,'merge',200),4:(8000,'new',200),8:(6000,'merge',200),9:(6000,'merge',200),11:(11000,'new',500)}
    for i in list(map(int,sys.argv[1:])) or list(cases):
        lam,mode,top=cases[i];v,n=E.dual(i,lam,mode,top=top);print(i,v,n,flush=True);assert v>2400
if __name__=='__main__':
    assert __debug__;main()
