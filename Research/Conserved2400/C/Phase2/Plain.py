from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Support import *
if __name__=='__main__':
 assert __debug__;sys.set_int_max_str_digits(0);dom=[n for n,v in json.loads((HERE/'TraceGrid.json').read_bytes()).items() if v[0]=='open'];ns=sys.argv[1:] or dom;r={}
 for n in ns:
  r[n]=supported(n,[],[],mode='trace',refine=True,plain=True);print(n,r[n],flush=True)
 (HERE/('Plain.json' if len(ns)==len(dom) else 'PlainPilot.json')).write_text(json.dumps(r))
