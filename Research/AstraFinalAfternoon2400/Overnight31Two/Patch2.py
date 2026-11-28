import re, py_compile
from pathlib import Path
base=Path("Research/AstraFinalAfternoon2400/Overnight31Two")
# --- Grow31: bail out on gigantic emissions ---
p=base/"Grow31.py"
t=p.read_text(encoding="utf-8-sig")
t=t.replace("""    got = DIVC.get(key)
    if got is not None:
        return got
    S = sigma_odd(z, f)
    Sbits = S.bit_length()""","""    got = DIVC.get(key)
    if got is not None:
        return got
    S = sigma_odd(z, f)
    Sbits = S.bit_length()
    if Sbits > 3000:
        DIVC[key] = tuple()
        return DIVC[key]""")
t=t.replace("""    S = sigma_odd(z, f)
    rem = S
    found = {}""","""    S = sigma_odd(z, f)
    if S.bit_length() > 20000:
        FAC[key] = tuple()
        return FAC[key]
    rem = S
    found = {}""")
p.write_text(t,encoding="utf-8"); py_compile.compile(str(p),doraise=True)
# --- Attach: multi-node chain attempts + atomic cache write ---
p=base/"Attach.py"
t=p.read_text(encoding="utf-8-sig")
t=t.replace("""def save_gen():
    GENFILE.write_text(json.dumps({str(k): v for k, v in GEN.items()}, separators=(',', ':')))""",
"""def save_gen():
    tmp = GENFILE.with_suffix('.tmp')
    tmp.write_text(json.dumps({str(k): v for k, v in GEN.items()}, separators=(',', ':')))
    tmp.replace(GENFILE)""")
old="""                if self.added_big < self.maxnew and (z, f) == target:
                    b = self.try_attach(ff, z, f, Cv)
                    big += b"""
new="""                if self.added_big < self.maxnew and Cv >= CERT_CAP and Cv.bit_length() <= self.MAXBITS and big < 2:
                    b = self.try_attach(ff, z, f, Cv)
                    big += b"""
assert old in t
t=t.replace(old,new)
p.write_text(t,encoding="utf-8"); py_compile.compile(str(p),doraise=True)
print("patched")
