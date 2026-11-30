"""Discovery: recover exact factors of last true Q^1 / Z^6 emission; not a primality source."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));import Factor as f
Z=28526906523160405601
if __name__=='__main__':
 d=7;n=int(f.s.cyclotomic_poly(d,f.x).subs(f.x,Z));k,v=f.work((Z,d,n));res=n
 for q in v:
  while res%q==0:res//=q
 print('RESIDUAL',res,flush=True);Path(__file__).with_name('ZBank.json').write_text(json.dumps({k:v})+'\n')
