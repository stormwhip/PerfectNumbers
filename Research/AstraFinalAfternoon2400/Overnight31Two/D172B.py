import sys
sys.path[:0]=["Research/AstraFinalAfternoon2400/Overnight31Two","Research/AstraFinalAfternoon2400/ThirtyOne","Research/Session20261126"]
from FastForest import sigma_odd
import sympy, time
S=sigma_odd(3152071073,18)
print("digits",len(str(S)))
print("isprime",sympy.isprime(S))
t=time.time(); fac=sympy.factorint(S, limit=10**6, use_ecm=True)
print("fac t",round(time.time()-t,1),{str(k)[:20]:v for k,v in fac.items()})
print("product ok",sympy.prod(k**v for k,v in fac.items())==S)
