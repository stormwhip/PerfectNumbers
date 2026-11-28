import py_compile
from pathlib import Path
base=Path("Research/AstraFinalAfternoon2400/Overnight31Two")
p=base/"Targeted.py"
t=p.read_text(encoding="utf-8-sig")
# add bank factor attachment inside candidate loop
old="""                if g.added_big >= chaincap:
                    break
                b = g.try_attach(g.ff, z, ff_, Core)
                added += b"""
new="""                if g.added_big >= chaincap:
                    break
                b = g.try_attach(g.ff, z, ff_, Core)
                added += b
                # bank-listed factors are prime divisors even when the stripped
                # residual is composite; certify those that are attachable
                if g.added_big < chaincap and Grow31.BANK is not None:
                    for x in Grow31.BANK.query(f'{z} {ff_ + 1}'):
                        if g.added_big >= chaincap:
                            break
                        if x < 2 ** 64 or x.bit_length() > g.MAXBITS:
                            continue
                        if x in g.tried or x in g.ff.owners:
                            continue
                        if not g.safe(x) or not sympy.isprime(x):
                            continue
                        if S % x != 0:
                            continue
                        g.tried.add(x)
                        if ensure_chain(x) is not None:
                            g.added_big += 1
                            added += 1
                            g.ff.add_owner(x, z)"""
assert old in t
t=t.replace(old,new)
# more patient cycles
t=t.replace("        if added == 0:\n            break","        if added == 0 and it > 3:\n            break")
p.write_text(t,encoding="utf-8"); py_compile.compile(str(p),doraise=True)
print("patched targeted bank factors")
