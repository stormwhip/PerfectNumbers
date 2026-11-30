"""Two raw domain checks: 19:432 first pivot and 7:906 internal ninth Euler."""
from VerifyFixed import sg,v,prime64
from math import gcd
B=10**2400;t=11842464881317660217;x=19**432;A=sg(19,432);assert prime64(t) and v(A,t)==1
f=1;left=[]
while x*(A//t)*t**f<=B:
 if f%2==0 or f%4==1:
  X=x*t**f;S=A*sg(t,f);od=S//(2 if f%2 else 1);a,b=v(od,19),v(od,t)
  if a<=432 and b<=f and S<=2*X and X*(od//(19**a*t**b))<=B:left.append(f)
 f+=1
assert f==69 and left==[1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24,25,26,28,29,30,32,33,34];print('19:432 tail',f,'raw admissible',left)
A=sg(7,906);h=range(1+3628*((10**7-1)//3628+1),47_000_000,3628);assert 47_000_000**9>10**69 and len(h)==10198 and all(gcd(q,A)==1 for q in h);print('7:906 internal ninth',len(h),'gcd=1 all')
