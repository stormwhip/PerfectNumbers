"""ECPP-backed low-axis continuation; replay independently of initial cut receipt."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));import R6X2Tree as T
from BigPrime import PrimeRegistry
EBOOK=json.loads((T.HERE/'R6X2Ecpp.json').read_bytes());Z4=3289652932220703861157184396049584803897764647659046806957697455759768543771889541937527069260664868505722603727415097774971259080149251175471
Z16=46962894124075107277461775389755713153529261519077

def install():
 base=T.state
 def state():
  r,a,h,g=base();rg=T.O.owner_registry();ec=PrimeRegistry(EBOOK);assert all(ec(int(n)) for n in EBOOK);T.O.owner_registry=lambda:lambda q:ec(q) if str(q) in EBOOK else rg(q);h=tuple(sorted(set(h)|set(map(int,EBOOK))|{762084809,1202196173,754346563,62617,21310316869,30526470103,8389,36943}));assert all(T.O.owner_registry()(q) for q in h);return r,a,h,g
 T.state=state;T.PATH.update({(10,2,4):Z4,(10,2,2,2):30526470103,(16,1):1202196173,(16,2):Z16,(16,5):Z16,(6,2):T.Q7,(6,2,2):T.Q72,(4,1):T.Q5})
if __name__=='__main__':install();print(json.dumps(T.check(int(sys.argv[1]),set(map(int,sys.argv[2:])))))
