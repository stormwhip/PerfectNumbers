"""Check history vs the two positive fibre batches (counts only, not price replay)."""
import json,gzip,sys
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from Check import hist,load,U,R,A
if not __debug__:raise SystemExit('no -O')
old=hist(); nine=load(A/'ElevenThirteen/ForestCoverage.json');scope=set(nine)|{'7:18'};odd=load(H/'Odd.json'); old['7:18']=(4534166740403,[2,4,6,8,12,22,28,30,36,40,42,46,58])
# Check 7^18 historical exact-domain complement from full compulsory output, forest and following Gemini cut.
g=7;e=18;t=4534166740403;G=lambda g,e:(g**(e+1)-1)//(g-1);r=G(g,e);a=1;assert r%t==0 and r%t**2;B=10**2400;f=1;dom=set()
while g**e*r*t**(f-1)<=B:
 if f%2==0 or f%4==t%4==1:
  X=g**e*t**f;z=r*G(t,f);D=z//(2 if f%2 else 1)
  while D%g==0:D//=g
  while D%t==0:D//=t
  if z%19 and z%g**(e+1) and z%t**(f+1) and X*D<=B and z<=2*X:dom.add(f)
 f+=1
pkt=json.loads(gzip.decompress((R/'FinalNight2400/LowSeven/Low18.json.gz').read_bytes()));prev=set(map(int,pkt['cases']));gem=next(row for row in load(R/'GeminiFrontier/November28/Results.json')['Entries'] if row['Key']==[7,18]);assert dom-prev-set(gem['Excluded'])==set(old['7:18'][1]);assert len(dom)==44 and len(prev)==30
now=[];summary={}
for path in sorted((U/'Pivots').glob('[0-9]*.json')):
 v=load(path);k=':'.join(map(str,v['key']));ev={int(f) for f,x in v['fibers'].items() if x['remaining']==[[],[]]}; od={int(f) for f,x in odd.get(k,{}).get('firsts',{}).items() if x[1]};
 if ev or od:
  assert k in scope and not (ev&od) and ev|od<=set(old[k][1]);assert old[k][0]==v['pivot'];summary[k]={'even':sorted(ev),'odd':sorted(od)};now.extend((k,f) for f in ev|od)
assert len(now)==len(set(now))==123 and sum(len(x['even']) for x in summary.values())==87
assert set(now)>={(k,int(f)) for k,x in odd.items() for f,z in x['firsts'].items() if z[1]}
# Older FinalNight records for these subjects have an exact same-key entry only for 7,18; earlier full removals cannot be counted as still-open keys.
fprev=load(R/'FinalNight2400/Results.json');assert {':'.join(map(str,r['Key'])) for r in fprev if ':'.join(map(str,r['Key'])) in scope}=={'7:18'}
surplus=load(H/'Surplus.json'); bonus={(k,int(f)) for k,fs in surplus.items() for f,r in fs.items() if r[1]};assert bonus=={('11:4',137),('13:4',101)} and not bonus.intersection(now)
for k,f in sorted(bonus):
 assert f in old[k][1] and f%2;summary[k]['odd_surplus']=[f]
assert 105 in old['13:4'][1] and ('13:4',105) not in set(now)|bonus;summary['13:4']['odd_child']=[105]
print('Three more from previously open odd firsts:',sorted(bonus|{('13:4',105)}),'total',len(now)+len(bonus)+1)
print('Exact first layers relative to historical covered lists:',[(k,len(v['even']),len(v['odd'])) for k,v in summary.items()]);print('No repeats vs frozen complete-first complements: even 87 + odd 36 = 123, not keys or shards.')
if '--write' in sys.argv:(H/'Net.json').write_text(json.dumps(summary,indent=1)+'\n')
else:assert load(H/'Net.json')==summary
