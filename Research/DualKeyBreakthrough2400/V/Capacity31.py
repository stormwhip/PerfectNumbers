"""Reapply the older exact divisor-window verifier rather than the author's compressed cap; GMP optionally accelerates big integers."""
from pathlib import Path
import sys
from functools import cache
v=Path(__file__).resolve().parent;sys.path.insert(0,str(v.parents[1]/'Conserved2400/D'));import Internal as I
I.R=10**11+1
if '--gmp' in sys.argv:
 sys.path.insert(0,str(v.parent/'A/scratch/dep'));import gmpy2 as g
 I.rt=cache(lambda n,k:g.iroot(n,k)[0]);I.A=g.mpz(I.A);I.C=g.mpz(I.C)
if __name__=='__main__':assert __debug__;I.sweep(39,20,int(sys.argv[1]),1)
