"""Apply power-cofactor cutoff on every Euler coordinate including axes and origin."""
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from OrderSlit import blocked,small,gcd,MIN,P,S

def run(exp,limit):
 Q=10**exp-1;regions={k:{'total':0,'mass':[],'fermat':[],'order':[],'open_count':0,'passed':0} for k in ('positive','i_axis','j_axis','origin')}
 for i in range(269):
  for j in range(102):
   reg=regions['positive' if i and j else 'i_axis' if i else 'j_axis' if j else 'origin'];reg['total']+=1;m=P**i*S**j;lo=2*m-1
   if lo>Q:reg['mass'].append([i,j]);continue
   if lo<MIN or lo+4*m*limit<=Q:reg['open_count']+=1;continue
   passed=False
   for k in range(1,(Q+1)//(2*m)+1,2):
    if gcd(k,7*11*19*P*S)>1:continue
    q=2*m*k-1
    if any(q%t==0 for t in small) or pow(2,q-1,q)!=1:continue
    passed=True;reg['passed']+=1
    if not blocked(q):reg['open_count']+=1;break
   else:reg['order' if passed else 'fermat'].append([i,j])
 for z in regions.values():assert z['total']==z['open_count']+sum(len(z[k]) for k in ('mass','fermat','order'))
 return dict(exponent=exp,limit=limit,regions=regions)
if __name__=='__main__':
 assert __debug__;z=run(593,4001);f=H/'WholeGrid.json'
 if '--record' in sys.argv:f.write_text(json.dumps(z,separators=(',',':'))+'\n',encoding='utf8')
 else:assert json.loads(f.read_bytes())==z
 print({k:{a:len(b) if isinstance(b,list) else b for a,b in r.items()} for k,r in z['regions'].items()})
