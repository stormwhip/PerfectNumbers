import re, py_compile
from pathlib import Path
base=Path("Research/AstraFinalAfternoon2400/Overnight31Two")
p=base/"Grow31.py"
t=p.read_text(encoding="utf-8-sig")
t2=re.sub(r"from sympy\.ntheory import ecm as _ecm`n\s*res = _ecm\(n, B1=30000, B2=300000, max_curve=80\)",
 "from sympy.ntheory import ecm as _ecm\n                    res = _ecm(n, B1=30000, B2=300000, max_curve=80)", t)
p.write_text(t2,encoding="utf-8")
for f in ("Grow31.py","Attach.py","EcppGen.py","ClassPoly.py"):
    py_compile.compile(str(base/f), doraise=True)
    print(f,"compiles")
