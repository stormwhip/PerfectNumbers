"""A full-key receipt authorizes one exact set difference, never a conditional count."""
import json,sys,csv
from pathlib import Path
P=Path(__file__).resolve().parent; R=P.parent
BASE='54c149443ca2260de1838bf0aa412b3c31555ba2';KEY=[19,432]
def project():
 a=json.loads((R/'Root19x358/OpenFrontier.json').read_bytes()); census={r['shard']:int(r['p']) for r in csv.DictReader((R/'FermatRootValuation/Results.csv').read_text('utf-8-sig').splitlines())};assert len(census)==3072
 old=a['ShardRemainders'];d={s:[k for k in ks if k!=KEY] for s,ks in old.items()};d={s:ks for s,ks in d.items() if ks};rev={}
 for s,ks in d.items():
  assert len(set(map(tuple,ks)))==len(ks)
  for p,e in ks:assert census[s]==p;rev.setdefault(f'{p},{e}',[]).append(s)
 assert old.keys()-d.keys()=={'P19_I00082'} and old['P19_I00082']==[KEY] and a['KeyToShards']=={**rev,'19,432':['P19_I00082']}
 roots={}
 for p in a['ByRoot']:
  ls=[ks for s,ks in d.items() if census[s]==int(p)];roots[p]={'Closed':sum(q==int(p) for q in census.values())-len(ls),'Open':len(ls),'Keys':sorted({e for ks in ls for _,e in ks})}
 z=dict(ClosedShards=len(census)-len(d),OpenShards=len(d),DistinctKeys=len(rev),SingletonShards=sum(len(ks)==1 for ks in d.values()));assert list(z.values())==[3035,37,46,29] and sum(map(len,d.values()))==50
 return {**a,**z,'BaselineCommit':BASE,'NewFullKeys':[KEY],'NewClosedShards':['P19_I00082'],'ConditionalOverlay':'Results.json','ByRoot':roots,'KeyToShards':rev,'ShardRemainders':d}
if __name__=='__main__':
 if not __debug__:raise SystemExit('require assertions')
 out=P/'OpenFrontier.json';z=project()
 if '--write' in sys.argv:out.write_text(json.dumps(z,indent=2)+'\n',encoding='utf8')
 assert json.loads(out.read_bytes())==z;print('PASS bidirectional projection: 3035/3072, 37 open, 46 keys, 29 singleton, 50 links')
