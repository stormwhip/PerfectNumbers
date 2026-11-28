import py_compile
from pathlib import Path
base=Path("Research/AstraFinalAfternoon2400/Overnight31Two")
p=base/"Targeted.py"
t=p.read_text(encoding="utf-8-sig")
t=t.replace("""                S = sigma_odd(z, ff_)
                if S <= 1:
                    continue""","""                if z.bit_length() * (ff_ + 1) > 120000:
                    continue
                S = sigma_odd(z, ff_)
                if S <= 1:
                    continue""")
p.write_text(t,encoding="utf-8"); py_compile.compile(str(p),doraise=True)
print("patched targeted")
