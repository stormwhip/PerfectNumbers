from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Support import *
if __name__=='__main__':
 assert __debug__;sys.set_int_max_str_digits(0);d=json.loads((HERE/'Delta3.json').read_bytes());ns=sys.argv[1:] or d['left'];out={}
 for n in ns:
  out[n]=supported(n,[],[],mode='trace',refine=True);print(n,out[n],flush=True)
 (HERE/('TraceGrid.json' if len(ns)==66 else 'TracePilot.json')).write_text(json.dumps(out))
