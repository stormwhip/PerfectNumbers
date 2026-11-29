"""Independent arbitrary-list exact-key projection; arithmetic is accepted separately."""
import json
from collections import Counter
from pathlib import Path
H=Path(__file__).resolve().parent;R=H.parents[1];load=lambda p:json.loads(p.read_bytes())
def project(frozen,full):
 s={(v,p,e) for v,ks in frozen['ShardRemainders'].items() for p,e in ks};keys={(p,e) for _,p,e in s};remove=set(full);assert len(remove)==len(full) and remove<=keys
 left={row for row in s if row[1:] not in remove};shardset={v for v,p,e in left};return {'total':3072,'closed':3072-len(shardset),'open':len(shardset),'keys':len({(p,e) for _,p,e in left}),'singleton':sum(n==1 for n in Counter(v for v,_,_ in left).values()),'shardRemainders':{v:[k for k in ks if tuple(k) not in remove] for v,ks in frozen['ShardRemainders'].items() if v in shardset}}
def registered():
 frozen=load(R/'AstraFinalAfternoon2400/OpenFrontier.json');reg=load(H.parent/'Results.json');full=[]
 for r in reg['newFullKeys']:
  assert r['status']=='VERIFIED_FULL' and (H.parent/r['arithmetic'].split()[0]).is_file();full.append(tuple(r['key']))
 actual=project(frozen,full);assert actual==reg['projection'];closed=set(frozen['ShardRemainders'])-actual['shardRemainders'].keys();assert closed==set(reg['newClosedShards']);return full,actual,closed
if __name__=='__main__':
 if not __debug__:raise SystemExit('no -O');
 f=load(R/'AstraFinalAfternoon2400/OpenFrontier.json');assert project(f,[])['keys']==50
 tests=[([(19,222)],(3032,40,49,32)), ([(19,222),(19,276)],(3033,39,48,31)), ([(7,34)],(3031,41,49,34))]
 for ks,t in tests:
  p=project(f,ks);assert tuple(p[k] for k in ('closed','open','keys','singleton'))==t
 full,p,delta=registered();print('PASS exact registered projection',full,sorted(delta),{k:v for k,v in p.items() if k!='shardRemainders'})
