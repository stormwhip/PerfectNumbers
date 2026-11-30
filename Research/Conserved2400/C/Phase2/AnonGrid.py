from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Support import *
if __name__=='__main__':
 assert __debug__;sys.set_int_max_str_digits(0);mode=sys.argv[1];f=HERE/('EmitGrid.json' if mode=='emit' else 'EmitPlusGrid.json');d=json.loads(f.read_bytes()) if f.exists() else {};out={};ns=sys.argv[2:] or [n for n,r in d.items() if r[0]=='open']
 for n in ns:
  out[n]=supported(n,[],[],mode=mode,refine=True,anon=True);print(n,out[n],flush=True) if out[n][0]!='open' or len(ns)<10 else None
 (HERE/('Anon'+mode+('Pilot' if len(sys.argv)>2 else '')+'.json')).write_text(json.dumps(out));print('new',sum(r[0]!='open' for r in out.values()),len(out))
