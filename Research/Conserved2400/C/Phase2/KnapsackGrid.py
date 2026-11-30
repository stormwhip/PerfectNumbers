from pathlib import Path
import sys,json,time
sys.path.insert(0,str(Path(__file__).resolve().parent));from Support import *
from TargetTariff import loss_knap
if __name__=='__main__':
 assert __debug__;sys.set_int_max_str_digits(0);start=time.monotonic();print('loss486x53',loss_knap(486,53,2,1),'built in',round(time.monotonic()-start,2),flush=True);mode=sys.argv[1];d=json.loads((HERE/('EmitGrid.json' if mode=='emit' else 'EmitPlusGrid.json')).read_bytes());out={}
 for n in sys.argv[2:] or [n for n,r in d.items() if r[0]=='open']:
  out[n]=supported(n,[],[],mode=mode,refine=True,exactloss=True);print(n,out[n],flush=True) if out[n][0]!='open' or len(sys.argv)>2 else None
 (HERE/('Knap'+mode+('Pilot' if len(sys.argv)>2 else '')+'.json')).write_text(json.dumps(out));print('solved',sum(r[0]!='open' for r in out.values()),len(out))
