"""Final E3 replay. No LP, external executable, network, or scipy; inherits proved roughness lemmas."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Dual3 import *

def run(L,hi,oh):
 R=17140000000002;Rp=514200000000002; M,refund,n=check(L);d.tariff=lambda:M
 print('L,edges,refund',L,n,refund,flush=True)
 H=[];cs={}
 for s in range(724,oh+1):
    q=min(lower_euler(3**s,1),lower_euler(3**s,2));k=856-s
    assert all(2*X*q*q*M[k-i]*max(A*R,Rp**(2*i))>3*B*refund for i in range(k+1)),('outer',s)
    if s<=hi:
        h=ceiling(s,R,Rp,M);H.append(h)
        if h:
            assert h<10**7;cs[s]=dict(d.scan(s,R,h))
 print('inner eliminated through',hi,'caps',H,'subgroups',cs,'outer eliminated through',oh,flush=True)
 return H,cs
if __name__=='__main__':run(1000000,758,758)
