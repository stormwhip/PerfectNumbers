"""Explicit new A-side inputs beyond ColdIndex / ColdSupplement. No Work, stage1, discovery or mutable registry globs."""
import hashlib,json,sys
from pathlib import Path
H=Path(__file__).resolve().parent;D=H.parent/'Root1930/Paired'

def verify():
 inputs=json.loads((H/'AInputs.json').read_bytes());assert set(inputs)=={'KCheck.py','H6Receipt.json','H6E6.json.gz','H6E12S6.json.gz'}
 for name,digest in inputs.items():
  raw=(D/name).read_bytes();assert hashlib.sha256(raw if name.endswith('.gz') else raw.replace(b'\r\n',b'\n')).hexdigest()==digest,name
 return list(inputs)
if __name__=='__main__':print('Additional required A inputs:',*verify(),sep='\n')
