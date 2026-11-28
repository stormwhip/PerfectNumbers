import re, py_compile
from pathlib import Path
base=Path("Research/AstraFinalAfternoon2400/Overnight31Two")
p=base/"Attach.py"
t=p.read_text(encoding="utf-8-sig")
t=t.replace("class Attach(Grow31.Grow):\n    MAXBITS = 420","class Attach(Grow31.Grow):\n    MAXBITS = 520")
# stronger residual factoring with perfect-power handling
old="""    def residual_factors(self, z, f, Cv, budget=25.0):
        \"\"\"Prime factors of the stripped residual Cv, for certification.\"\"\"
        out = []
        if Cv <= 1 or Cv.bit_length() > 800:
            return []
        if sympy.isprime(Cv):
            return [Cv]
        todo = [Cv]
        t0 = time.time()
        while todo and time.time() - t0 < budget:
            n = todo.pop(0)
            if n == 1:
                continue
            for p in Grow31.SMALL[:20000]:
                if p * p > n:
                    break
                if n % p == 0:
                    out.append(p)
                    while n % p == 0:
                        n //= p
            if n == 1:
                continue
            if sympy.isprime(n):
                out.append(n)
                continue
            g = None
            try:
                from sympy.ntheory import ecm as _ecm
                res = _ecm(n, B1=50000, B2=500000, max_curve=120)
                for x in res:
                    if 1 < x < n:
                        g = int(x)
                        break
            except Exception:
                g = None
            if g is None:
                continue
            todo.extend((g, n // g))
        return out"""
new="""    @staticmethod
    def iroot(n, k):
        if n < 2:
            return n
        x = 1 << ((n.bit_length() + k - 1) // k)
        while True:
            y = ((k - 1) * x + n // x ** (k - 1)) // k
            if y >= x:
                return x
            x = y

    def residual_factors(self, z, f, Cv, budget=45.0):
        \"\"\"Prime factors (possibly of perfect powers) of the stripped residual Cv.\"\"\"
        out = []
        if Cv <= 1 or Cv.bit_length() > 900:
            return []
        todo = [Cv]
        t0 = time.time()
        while todo and time.time() - t0 < budget:
            n = todo.pop(0)
            if n == 1:
                continue
            for p in Grow31.SMALL[:60000]:
                if p * p > n:
                    break
                if n % p == 0:
                    out.append(p)
                    while n % p == 0:
                        n //= p
            if n == 1:
                continue
            if sympy.isprime(n):
                out.append(n)
                continue
            # perfect power?
            done = False
            for e in (2, 3, 4, 5, 6):
                r = self.iroot(n, e)
                if r > 1 and r ** e == n:
                    todo.extend([r] * e)
                    done = True
                    break
            if done:
                continue
            g = None
            try:
                from sympy.ntheory import ecm as _ecm
                res = _ecm(n, B1=100000, B2=1000000, max_curve=200)
                for x in res:
                    if 1 < x < n and n % x == 0:
                        g = int(x)
                        break
            except Exception:
                g = None
            if g is None:
                continue
            todo.extend((g, n // g))
        return out"""
assert old in t
t=t.replace(old,new)
p.write_text(t,encoding="utf-8"); py_compile.compile(str(p),doraise=True)
print("patched Attach v7")
