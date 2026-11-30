"""Small Euler witnesses: exact q^alpha, actual two-target output, universal bound in q via order caps."""
from pathlib import Path
from functools import cache
from math import gcd,isqrt
import sys,json
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from RealAxis import banks,getk,X,D,A,p,s,B,Transfer,root,Y

def test(f,upper=1000):
 gs=banks(39,20); E=20*f//gcd(f,20);P=[q for q in range(5,upper+1,4) if all(q%j for j in range(2,isqrt(q)+1)) and q not in (p,s,7,11,19)];store={}
 @cache
 def U(i,j):return 1<<(((getk(gs,268-i,101-j)+15)//16)*(E//20))
 for q in P:
    if (q+1)%p==0 or (q+1)%s==0:continue
    assert D%q;closed=[];rest=[]
    a=1;qa=q
    while qa*X<=B:
        sig=(qa*q-1)//(q-1);i=j=0
        while sig%p==0:i+=1;sig//=p
        while sig%s==0:j+=1;sig//=s
        if i<=268 and j<=101 and all(sig%z for z in (7,11,19)):
            if qa**E*D**(E//f)*(Y//(p**i*s**j))**(39*E//20)*X**E<=B**E*U(i,j):rest.append(a)
        a+=4;qa*=q**4
    store[q]=rest
 print('small q all',len(store),'closed',sum(not u for u in store.values()),'alpha1 survive',sum(1 in u for u in store.values()),'max alpha',max(map(max,(u for u in store.values() if u))))
 return store
if __name__=='__main__':assert __debug__;test(int(sys.argv[1]))
