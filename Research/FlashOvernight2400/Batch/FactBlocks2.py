"""Fully factor the small residual cyclotomic blocks that feed the (19,46) q^6 cells.

Blocks (after removing every prime factor <=10^6 and every bank-rootable prime):
  Phi3(A6)/3, Phi5(A6)/(5*101*421)/63527827681, Phi7(Dp)/7,
  Phi9(Dp)/(163*20269), Phi15(Dp)/165781785840841
Any newly certified prime factor r > 10^6 is a legal forest root for the cells that
contain the block and gives a net forest gain >= r^2 (usually r^3).
Discovery side; factorint is only a search aid, all use is re-verified exactly later.
"""
import sys, time, json
from pathlib import Path

sys.set_int_max_str_digits(0)
import sympy
from sympy import factorint, isprime

REPO = Path(r"E:\PerfectNumbers")
sys.path.insert(0, str(REPO / 'Research/Conserved2400/C/Phase2'))
import Other46 as O
g0, Dp = O.g0, O.D


def phi(base, d):
    return int(sympy.cyclotomic_poly(d, sympy.Symbol('x')).subs(sympy.Symbol('x'), base))


BLOCKS = {}
p3 = phi(g0, 3)
assert p3 % 3 == 0
BLOCKS['Phi3A6'] = p3 // 3
p5 = phi(g0, 5)
den = 5 * 101 * 421 * 63527827681
assert p5 % den == 0, ('Phi5A6 remainder', p5 % den)
BLOCKS['Phi5A6'] = p5 // den
p7 = phi(Dp, 7)
assert p7 % 7 == 0
BLOCKS['Phi7Dp'] = p7 // 7
p9 = phi(Dp, 9)
d9 = 163 * 20269
assert p9 % d9 == 0
BLOCKS['Phi9Dp'] = p9 // d9
p15 = phi(Dp, 15)
assert p15 % 165781785840841 == 0
BLOCKS['Phi15Dp'] = p15 // 165781785840841


def main():
    out = {}
    budget = float(sys.argv[1]) if len(sys.argv) > 1 else 900.0
    t00 = time.time()
    for name in ['Phi3A6', 'Phi5A6', 'Phi7Dp', 'Phi9Dp', 'Phi15Dp']:
        n = BLOCKS[name]
        print(f'--- {name} bits={n.bit_length()} digits={len(str(n))} '
              f'prime={isprime(n) if n.bit_length()<400 else "?"}', flush=True)
        if n.bit_length() < 400 or name in ('Phi3A6', 'Phi5A6'):
            t0 = time.time()
            try:
                f = factorint(n)
            except Exception as e:
                print('  factorint ERR', repr(e)[:120], flush=True)
                f = {}
            print(f'  factorint -> {[(str(k), v, isprime(k)) for k, v in f.items()]} '
                  f'in {round(time.time()-t0,1)}s', flush=True)
            out[name] = {str(k): v for k, v in f.items()}
        if time.time() - t00 > budget:
            print('budget reached', flush=True)
            break
    (REPO / 'Research/FlashOvernight2400/Batch/blocks46_out.json').write_text(json.dumps(out, indent=1))


if __name__ == '__main__':
    assert __debug__
    main()
