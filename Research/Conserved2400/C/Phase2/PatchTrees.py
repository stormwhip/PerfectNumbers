"""Reprice only genuine open terminal leaves of an earlier valid complete splitting, then attach a NEW exhaustive ordinary branch only if needed."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from MaskTree import *

def terminals(x,path=()):
 for f,r in x['leaf'].items():
  if r[0]=='open':
   t=(*path,(x['pivot'],int(f)))
   if f in x['child']:yield from terminals(x['child'][f],t)
   else:yield t

def verify_top_lax(n,x,mode,extra=(),absent=()):
 out=sample(n,x['pivot'],mode,extra,absent=absent);assert json.loads(json.dumps(out['leaf']))==x['leaf'] and out['tail']==x['tail'] and all(x['leaf'][f][0]=='open' for f in x['child'])
 for f,y in x['child'].items():verify_top_lax(n,y,mode,(*extra,(x['pivot'],int(f))),absent)

def patch(n,top_raw,basefile,mode,depth=1,ignoreproof=False):
 ab=ban5(n) if basefile.startswith('No5') else [];tr=top_raw[n]['tree'];sub={};left=0
 for e in terminals(tr):
  k=';'.join(f'{p}:{v}' for p,v in e);result=supported(n,[],ab,mode=mode,plain=True,refine=True,extra=e)
  if result[0]=='open':
   x=search(n,mode,depth,extra=e,absent=ab);res=open_count(x);sub[k]={'tree':x,'base':result};left+=res
  else:sub[k]={'base':result}
 return {'win':left==0,'treefile':basefile,'mode':mode,'patch':sub,'left':left,'floor':2400 if left==0 else 0}

def verify_patch(n,r):
 arr=json.loads((HERE/r['treefile']).read_bytes())[n];ab=ban5(n) if r['treefile'].startswith('No5') else [];tr=arr['tree'];verify_top_lax(n,tr,arr['mode'],absent=ab);needed=set()
 for e in terminals(tr):
  k=';'.join(f'{p}:{v}' for p,v in e);needed.add(k);a=r['patch'][k];res=supported(n,[],ab,mode=r['mode'],plain=True,refine=True,extra=e);assert list(res[:2])==a['base'][:2]
  if res[0]=='open':validate(n,a['tree'],r['mode'],e,absent=ab)
 assert needed==set(r['patch']) and r['win']
if __name__=='__main__':
 assert __debug__;sys.set_int_max_str_digits(0);base,mode,d=sys.argv[1:4];ns=sys.argv[4:];ds=json.loads((HERE/base).read_bytes());out={};fn=HERE/f'Patch_{mode}_{d}_{ns[0].replace(",","x")}.json'
 for n in ns:
  r=patch(n,ds,base,mode,int(d));out[n]=r;fn.write_text(json.dumps(out));print(n,'remaining',r['left'],flush=True)
