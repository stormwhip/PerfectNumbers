import py_compile
from pathlib import Path
base=Path("Research/AstraFinalAfternoon2400/Overnight31Two")
p=base/"Attach.py"
t=p.read_text(encoding="utf-8-sig")
old="""    t0 = time.time()
    rows = EcppGen.make_chain(q)
    if rows is None:
        return None"""
new="""    t0 = time.time()
    rows = None
    for attempt in range(3):
        rows = EcppGen.make_chain(q)
        if rows is not None:
            break
    if rows is None:
        return None"""
assert old in t
t=t.replace(old,new)
p.write_text(t,encoding="utf-8"); py_compile.compile(str(p),doraise=True)
p=base/"Targeted.py"
t=p.read_text(encoding="utf-8-sig")
t=t.replace("        if added == 0 and it > 3:\n            break","        if added == 0 and it > 7:\n            break")
p.write_text(t,encoding="utf-8"); py_compile.compile(str(p),doraise=True)
print("patched retry")
