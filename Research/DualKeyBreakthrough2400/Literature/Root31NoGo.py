"""Report a concrete necessary-condition survivor under all frozen proof methods, never a candidate OPN."""
import json
from pathlib import Path
H=Path(__file__).resolve().parent
if __name__=='__main__':
 z=json.loads((H/'Root31Frozen.json').read_bytes());print('h  pivot   first-unexcluded exponent ; certified surviving test-bound, not OPN witness')
 for h,v in z.items():
  j=v['remaining_second'][0];a=[]
  for f in ('Strong','Packet'):
   fp=H/f'Root31{f}{h}.json'
   if fp.exists():a.append(json.loads(fp.read_bytes())['rows'][str(j)])
  print(h,j,max(a),v['floor'])
