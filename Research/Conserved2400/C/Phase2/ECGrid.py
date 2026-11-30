from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Support import *
if __name__=='__main__':
 assert __debug__;sys.set_int_max_str_digits(0);d=json.loads((H/'Result.json').read_bytes());wide='--plus' in sys.argv;emit='--emit' in sys.argv;names=[n for n in sys.argv[1:] if n not in ('--plus','--emit')] or d['left'];out={}
 for n in names:
  out[n]=supported(n,[],[],mode=('emitplus' if wide else 'emit') if emit else ('ecplus' if wide else 'ec'),refine=True);print(n,out[n],flush=True) if out[n][0]!='open' or len(names)<20 else None
 (HERE/((('EmitPlusGrid.json' if wide else 'EmitGrid.json') if emit else ('ECPlusGrid.json' if wide else 'ECGrid.json')) if len(names)==len(d['left']) else 'ECPilot.json')).write_text(json.dumps(out));print('count',sum(row[0]!='open' for row in out.values()),len(out))
