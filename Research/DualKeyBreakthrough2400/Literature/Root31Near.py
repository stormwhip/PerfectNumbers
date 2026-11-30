"""Targeted honest subsidiary fiber: 31^2,331^282,1830611537^52. Keep independent of whole-first status."""
from pathlib import Path
import sys,time,json
from itertools import product
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));from Root31Split import Split,B,sig,fetch
h=282;r=1830611537;f=52

def go(auth,saves):
 s=Split(h,256,auth,3);assert s.r==r;X=s.X0*r**f;S=s.S0*sig(r,f);P=[(r,f)];a=s.inspect(P,S,X,False);assert a is not None;q=max(set(a[3])-{3});assert q==107;low=B+1;rr={}
 for e,X2,S2,lock in s.split(q,X,S,0,a[0]):
  b=s.inspect(P+[(q,e)],S2,X2,lock)
  if b is None:continue
  v=s.evaluate(b,lock);w=B+1
  if v<=B:
   rem=set(b[3]);p=max(rem); assert p not in b[0]
   lows=[]
   for g,X3,S3,lk in s.split(p,X2,S2,lock,b[0]):
    c=s.inspect(P+[(q,e),(p,g)],S3,X3,lk)
    if c is not None:
     cc=s.evaluate(c,lk);w=min(w,cc)
     if cc<=B:lows.append([g,len(str(cc))-1])
   v=max(v,w);print('third',q,e,p,len(lows),lows[:6],flush=True)
  low=min(low,v);rr[e]=min(2400,len(str(v))-1)
 out={'h':h,'r':r,'f':f,'q':q,'floor_capped':min(2400,len(str(low))-1),'strict':low>B,'floors':rr};print(out,flush=True); fp=HERE/'Root31Near.json'
 if saves and auth:fp.write_text(json.dumps(out,indent=1)+'\n',encoding='utf8')
 if '--verify' in sys.argv:assert json.loads(json.dumps(out))==fetch(fp)
 return out
if __name__=='__main__':assert __debug__;go('--discover' not in sys.argv,'--save' in sys.argv)
