import sys
from pathlib import Path
R=Path("Research")
sys.path[:0]=[str(R/"AstraFinalAfternoon2400/ThirtyOne"),str(R/"Session20261126")]
import json, gzip
from math import gcd
from Replay import state, B, P, valuation
from PivotCheck import C
Pkt=R/"AstraFinalAfternoon2400/ThirtyOne/Certificate2Extended.json.gz"
p=json.loads(gzip.decompress(Pkt.read_bytes()))
ecpp=p["ecpp"]
def prime(z):
    assert type(z)==int and z>2
    q=z
    if q>=2**64:
        assert str(q) in ecpp
        for a in ecpp[str(q)]:
            assert a[0]==q
            q=C.pc.level(*a)
    assert C.pc.prime64(q); return True
n=p["cases"]["16"]
row=((31,2),(331,16))
s=C.State(list(row))
print("X digits",len(str(s.X)),"D digits",len(str(s.D)))
print("v_D:", {z:valuation(s.D,z) for z in n["roots"]})
print("present",s.present,"bad",s.bad,"fixed_euler",s.fixed_euler)
F=C.Forest(s,n["roots"],n["owners"],n["head"],record=True)
b,mark=F.lower()
print("lower digits",len(str(b))-1,"mark",mark)
for z,h in F.c.items():
    print("root",z,"h",h,"node0 digits",len(str(F.node(z,h,0)))-1,"node1",len(str(F.node(z,h,1)))-1,"kids",len(F.kids[z]))
print("witness:")
for z,f,Cc in F.witness(mark):
    print("  node",z,"f",f,"Cdigits",len(str(Cc)) if Cc else 0, "kids?", len(F.kids[z]))
