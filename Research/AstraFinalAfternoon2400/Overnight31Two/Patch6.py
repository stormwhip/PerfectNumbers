import py_compile
from pathlib import Path
base=Path("Research/AstraFinalAfternoon2400/Overnight31Two")
# Attach: add generated primes into divisor scan
p=base/"Attach.py"
t=p.read_text(encoding="utf-8-sig")
t=t.replace("""    def try_attach(self, ff, z, f, Cv):""","""    def all_divisors(self, z, f):
        base = Grow31.divisors(z, f)
        if not GEN:
            return base
        S = sigma_odd(z, f)
        out = list(base)
        for q in GEN:
            if q in self.ff.owners if hasattr(self, 'ff') else False:
                continue
            if q in out:
                continue
            if S % q == 0:
                out.append(q)
        return tuple(out)

    def try_attach(self, ff, z, f, Cv):""")
t=t.replace("            for q in Grow31.divisors(z, f):\n                if not self.safe(q) or not Grow31.cert(q):",
            "            for q in self.all_divisors(z, f):\n                if not self.safe(q) or not Grow31.cert(q):")
p.write_text(t,encoding="utf-8"); py_compile.compile(str(p),doraise=True)
# Targeted: cycle attach + repair
p=base/"Targeted.py"
t=p.read_text(encoding="utf-8-sig")
t=t.replace("""        print('  added chains this round', added, flush=True)
        if added == 0:
            break""","""        print('  added chains this round', added, flush=True)
        # repair rounds propagate the new owners to the binding candidates
        for k in range(120):
            v2, a2, m2, w2 = g.step()
            if v2 > g.best_v:
                g.best_v = v2
                g.best_own = dict(g.ff.owners)
            if a2 == 0 and m2 == 0:
                break
        print('  after repair digits', len(str(g.ff.lower()[0])) - 1, flush=True)
        if added == 0:
            break""")
p.write_text(t,encoding="utf-8"); py_compile.compile(str(p),doraise=True)
print("patched cycle")
