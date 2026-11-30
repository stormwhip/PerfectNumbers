from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Support import *
RATE=((39,20),(79,40),(99,50),(2,1))
if __name__=='__main__':
 assert __debug__;sys.set_int_max_str_digits(0);mode=sys.argv[1];names=sys.argv[2:];file=HERE/('EmitPlusGrid.json' if mode=='emitplus' else 'EmitGrid.json');d=json.loads(file.read_bytes()) if file.exists() else {};names=names or [n for n,r in d.items() if r[0]=='open'];out={}
 for n in names:
  out[n]=supported(n,[],[],mode=mode,refine=True,tariffs=RATE);print(n,out[n],flush=True) if out[n][0]!='open' or len(names)<10 else None
 (HERE/('Prices'+mode+('Pilot' if len(sys.argv)>2 else '')+'.json')).write_text(json.dumps(out));print('new',sum(r[0]!='open' for r in out.values()),len(out))
