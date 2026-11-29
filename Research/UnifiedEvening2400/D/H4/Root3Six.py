"""Eliminate the six remaining root-3 H=2 role pairs, uniformly in all even exponents; explicit modular powers witness even orders."""
from pathlib import Path
import sys
if not __debug__:raise RuntimeError('must not disable assertions')
sys.path.insert(0,str(Path(__file__).resolve().parent));from Root3AllFinal import run
pairs={(5,17):(16,16),(5,29):(28,14),(17,5):(4,4),(23,5):(4,4),(29,5):(4,2),(307,5):(4,4)}
def close(S):
 assert set(S)==set(pairs)
 for (r,q),(a,b) in pairs.items():
  assert q%3==2 and pow(3,a//2,q)==q-1 and pow(r,b//2,q)==q-1
 print('all six have q=2 mod3, ord_q(3) even and ord_q(r) even. Canonical root 3 implies H>=3, uniformly.')
if __name__=='__main__':close((r,q) for r,q,_ in run())
