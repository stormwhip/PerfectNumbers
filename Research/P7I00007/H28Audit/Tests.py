"""Cheap adversarial tests for the h28 arithmetic and proof grammar."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));import Check as C

def rejects(f):
 try:f()
 except (AssertionError,KeyError):return
 raise AssertionError('accepted a false witness')

def main():
 assert __debug__
 m=C.P**19;q=2*m-1
 assert C.exterior(q-2,19) and not C.exterior(q,19) and not C.exterior(3*q,19)
 # Random small cofactors of candidate q values: the guard must never
 # declare the product coprime just because of its size or CRT placement.
 for n in (2,6,10,14):
  cand=n*m-1
  for k in (1,3,17,2*m+11):assert not C.exterior(cand*k,19)
 state=C.prefix('3',(),19);assert state is not None
 accepts=lambda p:True  # not used in production; isolate ownership/ordinary guards.
 rejects(lambda:C.graph(state,[419],[[419,419]],accepts,19));rejects(lambda:C.graph(state,[419],[[q,419]],accepts,19));rejects(lambda:C.graph(state,[419],[[17,13],[13,17]],accepts,19))
 rejects(lambda:C.debit(1,(),[419],{C.P+1:[]},state,19))
 print('PASS: exterior-overlap guards, duplicated root, possible Euler vertex, unreachable cycle, supplier/non-supplier collision')
if __name__=='__main__':main()
