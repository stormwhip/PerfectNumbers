import py_compile
from pathlib import Path
base=Path("Research/AstraFinalAfternoon2400/Overnight31Two")
p=base/"Attach.py"
t=p.read_text(encoding="utf-8-sig")
start=t.index("    def residual_factors(self, z, f, Cv, budget=45.0):")
end=t.index("    def try_attach(self, ff, z, f, Cv):")
new='''    def residual_factors(self, z, f, Cv, budget=0.0):
        """Fast: prime residuals, perfect powers of primes, and small composites only."""
        if Cv <= 1 or Cv.bit_length() > 900:
            return []
        if Cv < 10 ** 6:
            return []
        if sympy.isprime(Cv):
            return [Cv]
        bits = Cv.bit_length()
        out = []
        if bits <= 130:
            try:
                fac = sympy.factorint(Cv)
            except Exception:
                fac = None
            if fac and all(sympy.isprime(p) for p in fac):
                return list(fac)
            return []
        for e in (2, 3, 4, 5, 6):
            if bits * 1.0 / e > 600:
                continue
            r = self.iroot(Cv, e)
            if r > 1 and r ** e == Cv and sympy.isprime(r):
                return [r] * e
        return []

    @staticmethod
    def iroot(n, k):
        if n < 2:
            return n
        x = 1 << ((n.bit_length() + k - 1) // k)
        while True:
            y = ((k - 1) * x + n // x ** (k - 1)) // k
            if y >= x:
                return x
            x = y

'''
t=t[:start]+new+t[end:]
p.write_text(t,encoding="utf-8"); py_compile.compile(str(p),doraise=True)
print("patched residual_factors fast")
