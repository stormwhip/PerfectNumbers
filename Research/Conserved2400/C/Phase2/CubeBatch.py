"""Full 16-branch support splits on actual residual after best direct certificate. No subset can stand in for a positive result."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Support import *
def cube(n,mode):
 rows={}
 for a in range(16):
  ps=[z for j,z in enumerate(SM) if a>>j&1];rs=supported(n,ps,[z for z in SM if z not in ps],mode=mode,refine=True);rows[str(a)]=rs
 return rows
if __name__=='__main__':
 assert __debug__;sys.set_int_max_str_digits(0);mode=sys.argv[1];names=sys.argv[2:];out={}
 if not names:
  tab=json.loads((HERE/('EmitPlusGrid.json' if mode=='emitplus' else 'EmitGrid.json')).read_bytes());names=[n for n,v in sorted(tab.items(),key=lambda r:-(r[1][1] or 0)) if v[0]=='open']
 for n in names:
  out[n]=cube(n,mode);print(n,[a for a,v in out[n].items() if v[0]=='open'],flush=True)
  # recoverable checkpoint, only valid after required exact 16 leaves are available
  (HERE/('Cube'+mode+('Pilot' if len(sys.argv)>2 else '')+'.json')).write_text(json.dumps(out))
