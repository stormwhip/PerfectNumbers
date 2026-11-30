"""Isolated exact checks; no network, writes or mutable discovery dependencies."""
from pathlib import Path
from subprocess import run
import sys
v=Path(__file__).resolve().parent
if __name__=='__main__':
 assert __debug__
 for rel,args in [('Frozen.py',[]),('../Literature/NearPremium.py',['18']),('EulerCheck.py',[]),('HeadCheck.py',['602']),('TheoryCheck.py',[]),('SevenCheck.py',[]),('ForestCheck.py',[]),('ForestCheck.py',['--boost']),('EulerCheck.py',['--rebate']),('RoughCheck.py',['100000000000','100000000000']),('HeadCheck.py',['599','10']),('HeadCheck.py',['598','11']),('PowerCheck.py',[]),('JoinCheck.py',[]),('JoinCheck.py',['--592']),('Domain31.py',[]),('ForestCheck.py',['--third']),('FinalSeven.py',[]),('Axis31.py',[]),('Kernel3.py',[]),('Tariff36.py',[]),('SizeGrid.py',[]),('OrderCheck.py',[]),('OrderCheck.py',['WholeGrid.json'])]:
  print('V replay:',rel,*args,flush=True);run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(v/rel),*args],check=True)
 print('V accepted scoped checks only; no closure of either full key or shard.')
