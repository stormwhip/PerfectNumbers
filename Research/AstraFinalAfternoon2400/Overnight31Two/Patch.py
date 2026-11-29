import re
from pathlib import Path
base=Path("Research/AstraFinalAfternoon2400/Overnight31Two")
p=base/"Attach.py"
t=p.read_text(encoding="utf-8-sig")
# cap residual factoring by size
t=t.replace("        if Cv <= 1:\n            return out\n        if sympy.isprime(Cv):\n            return [Cv]",
            "        if Cv <= 1 or Cv.bit_length() > 800:\n            return []\n        if sympy.isprime(Cv):\n            return [Cv]")
# limit chain attempts: one per step, from the last witness node only
old="""                b = self.try_attach(ff, z, f, Cv)
                big += b
                # also handle neighbouring candidates of this binding node
                for stepf in (-2, 2, -4, 4):
                    f2 = f + stepf
                    if f2 < 0 or self.added_big >= self.maxnew:
                        continue
                    S2 = sigma_odd(z, f2)
                    if S2 <= 1:
                        continue
                    Cv2 = ff.entry(z, f2)[1]
                    if Cv2 > 1 and Cv2 >= CERT_CAP:
                        big += self.try_attach(ff, z, f2, Cv2)"""
new="""                if self.added_big < self.maxnew and (z, f) == target:
                    b = self.try_attach(ff, z, f, Cv)
                    big += b"""
assert old in t
t=t.replace(old,new)
# target = last witness node (deepest binding)
t=t.replace("        wit = list(ff.witness(mark))\n        wnodes = {z for (z, f, Cv) in wit}\n        added = moved = big = 0",
            "        wit = list(ff.witness(mark))\n        wnodes = {z for (z, f, Cv) in wit}\n        target = (wit[-1][0], wit[-1][1]) if wit else None\n        added = moved = big = 0")
p.write_text(t,encoding="utf-8")
import py_compile; py_compile.compile(str(p),doraise=True); print("patched Attach ok")
