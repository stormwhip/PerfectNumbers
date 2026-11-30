"""Post-Phi emitter ECPP dictionary; directed hints are only activated when actual complete rows are divisible."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from ECGraph import *
@cache
def emitgraph(extended=False,maskbank=False):
 vs,es,old=ecgraph(True);pack=json.loads((HERE/'EmitCerts.json').read_bytes());ec=dict(pack['ec']);edges=list(map(tuple,pack['edges']));extra=[]
 if extended:
  pk=json.loads((HERE/'V3.json').read_bytes());ec.update(pk['ec']);extra=list(map(tuple,pk['edges']))
 if extended=='trace' or type(extended)==int and extended>=1:
  pk=json.loads((HERE/'TraceEC.json').read_bytes());ec.update(pk['ec']);extra+=list(map(tuple,pk['edges']))
 if type(extended)==int:
  for i in range(2,extended+1):
   pk=json.loads((HERE/f'LoopEC{i}.json').read_bytes());ec.update(pk['ec']);extra+=list(map(tuple,pk['edges']))
 if maskbank:
  pk=json.loads((HERE/'MaskEC.json').read_bytes());ec.update(pk['ec']);extra+=list(map(tuple,pk['edges']))
 if maskbank in ('special','brace'):
  pk=json.loads((HERE/'M230EC.json').read_bytes());ec.update(pk['ec']);extra+=list(map(tuple,pk['edges']))
 if maskbank=='brace':
  pk=json.loads((HERE/'BraceEC.json').read_bytes());ec.update(pk['ec']);extra+=list(map(tuple,pk['edges']))
 @cache
 def ck(n):
  if str(n) not in ec:return old(n)
  z=n
  for row in ec[str(n)]:assert row[0]==z;z=C.pc.level(*row)
  assert C.pc.prime64(z);return True
 return sorted(set(vs)|{a for a,b in edges+extra}),sorted(set(es)|set(edges+extra)),ck
