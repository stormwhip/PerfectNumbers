"""Exact root-child replay with additional certified factors; no full original claim."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from R6Height28 import *
from R6Owners import EX,augment

def try_leaf(rows,scope,h):
 try:return close_leaf(rows,scope,h)
 except AssertionError as err:
  if err.args!=(('open_leaf',scope),):raise
  return dict(scope=scope,closed=False)
if __name__=='__main__':
 r,s,ax=setup();reg=augment(O.owner_registry());O.owner_registry=lambda:reg
 for e in map(int,sys.argv[1:]):
  assert e in ax['open'];print(json.dumps(try_leaf({**r,P:e},s+[P,e],(*H,*EX))),flush=True)
