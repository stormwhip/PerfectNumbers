import sys, time
sys.path.insert(0,"Research/AstraFinalAfternoon2400/Overnight31Two")
import EcppGen, sympy
from math import isqrt
vals=[7782174191810744518639253186507963804798905197224161119519819313,
374768418499549805629137175088227541821231871030776782585206989374633342971664835591301227901930657933200883741816153,
455707818302318940319193720669368284177191057]
for n in vals:
    print("n bits",n.bit_length(),"digits",len(str(n)),"prime",sympy.isprime(n))
    t0=time.time()
    row,q=EcppGen.make_level(n)
    print("  level", "OK q digits "+str(len(str(q))) if row else "FAILED","t",round(time.time()-t0,1),flush=True)
