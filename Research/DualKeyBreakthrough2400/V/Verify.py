"""Isolated exact checks; no network, writes or mutable discovery dependencies."""
from pathlib import Path
from subprocess import run
import sys
v=Path(__file__).resolve().parent
if __name__=='__main__':
 assert __debug__
 for rel,args in [('Frozen.py',[]),('../Literature/NearPremium.py',['18']),('EulerCheck.py',[]),('HeadCheck.py',['602']),('TheoryCheck.py',[]),('SevenCheck.py',[]),('ForestCheck.py',[]),('ForestCheck.py',['--boost']),('EulerCheck.py',['--rebate']),('RoughCheck.py',['100000000000','100000000000']),('HeadCheck.py',['599','10']),('HeadCheck.py',['598','11']),('PowerCheck.py',[]),('JoinCheck.py',[]),('JoinCheck.py',['--592']),('Domain31.py',[]),('ForestCheck.py',['--third']),('FinalSeven.py',[]),('Axis31.py',[]),('Kernel3.py',[]),('Tariff36.py',[]),('SizeGrid.py',[]),('OrderCheck.py',[]),('OrderCheck.py',['WholeGrid.json'])]:
  print('V replay:',rel,*args,flush=True);run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(v/rel),*args],check=True)
 if '--full' in sys.argv:
  run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(v/'ParallelSeven.py'),'Graft1.json','Graft2.json','Split1.json','Split2.json','Split3.json','Nested1.json','Four1.json','Four2.json','Four3.json','--jobs','6'],check=True)
  for rel,args in [('ReserveCapacity.py',['16','6']),('Reserve31.py',['16']),('ReserveCapacity.py',['12','7']),('Reserve31.py',['12']),('Axis31.py',['12'])]:
   print('V replay:',rel,*args,flush=True);run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(v/rel),*args],check=True)
  print('Full named-batch and reserve replay passed on the inherited historical foundation.')
 else:
  print('Partial replay passed; use --full for named-batch and reserve arithmetic.')
 print('No shard emptied. The other key remains open.')
