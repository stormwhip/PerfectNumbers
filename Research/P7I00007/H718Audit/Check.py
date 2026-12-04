"""Cold coverage/projection audit. Does not promote a component, key, shard, or ledger."""
from collections import Counter,defaultdict
from hashlib import sha256
from itertools import chain
from math import gcd,isqrt
from pathlib import Path
import argparse,csv,gzip,io,json,sys
H=Path(__file__).resolve().parent;R=H.parents[1];B=10**2400;P=4534166740403;ID='P7_I00007';KEY=(7,18);ORDER=(19,7,11,31,13,3,5,17)
ASSIGNED=(2,4,6,12,22,28,30,36,40,42,46,58)
PINS={
 'FermatRootValuation/Results.csv':'316f7da065497b4a4b69801f9bbe59816dbe634a90ba550804f03c8e9b4a0ea4',
 'TeichmullerValuation/Audit2400.json':'478da30b526237e24ba962de157632efeebeaffa0308568df3c432be4cfba8d0',
 'TeichmullerValuation/GeminiBatchAudit2400.json':'f46c31d87ff77cb4146d6056356326867f62ceffc16da7e69c7825d77424ab8c',
 'EveningMerge/Audit.json':'3b2f4f0ca434f011e527009ffd773475084a8d81148133fa1edf04cc1611afd1',
 'NightMerge/Audit.json':'3efc593b3950340cee799f0be02ee19be4c1c1caf1b8f501eefb3021dcb5d902',
 'Midday/Delta.json':'39bf18fbe8650afa1f198f78fdcb1e5d6dbbb16c71a75f86e374b4800795a129',
 'FinalSprint/Delta.json':'ba1775dc1848c11b06395247d9d09a3c121f126514d552ea9dd3582bc1cd40dc',
 '../StudyDec02/Key11x6/OpenFrontier.json':'cd77f46552d0ecffac2e515f5196037fd49716bd5afafa85d991f4c402e8322c',
 'FinalNight2400/LowSeven/Low18.json.gz':'b68b20069c0c73143109afefcd4e54e999fbe24933d26e5f0963587cfdaeb7e0',
 'FlashOvernight2400/Keys7low/718/certs/Closed718_h8.json':'64e2ac5961f443b8d47145ac5147c56b1f7126a0a14e735360db0ee8afbacb8e',
 'GeminiFrontier/November28/Certificates.json':'ef8ade9bd3fbce68c80ccc66f33041cc32313f7dd29810529a9201ce5f055bc8',
 'FlashOvernight2400/Keys7low/718/Residual718.json':'ee07fc2269e4c362dccac4e8bdd7409e71d16ccf8964280788ad65d9fa196d9e'}
def raw(path):
 d=(R/path).read_bytes();z=d if path.endswith('.gz') else d.replace(b'\r\n',b'\n');assert sha256(z).hexdigest()==PINS[path],path;return gzip.decompress(z) if path.endswith('.gz') else z

def parse(data):
 def uniq(items):
  d=dict(items);assert len(d)==len(items);return d
 return json.loads(data,object_pairs_hook=uniq)

def load(name):return parse(raw(name))
def sigma(p,a):return (p**(a+1)-1)//(p-1)
def one(rows):
 a,=rows;return a

def cover(legal,groups):
 vals=list(chain.from_iterable(groups));assert len(vals)==len(set(vals)) and set(vals)==set(legal),'coverage hole, duplicate or out-of-scope valuation'

def domain():
 # The two primes are small enough for full deterministic trial division.
 assert all(P%d for d in range(2,isqrt(P)+1)) and all(419%d for d in range(2,isqrt(419)+1));assert sigma(7,18)==419*P and gcd(7*419,P)==1
 first=7**18*419;assert first*P**188<=B<first*P**189
 kept=[];removed=defaultdict(list)
 for h in range(1,189):
  if h%2:
   assert P%4==3;removed['odd'].append(h);continue
  X=7**18*P**h;S=sigma(7,18)*sigma(P,h);assert S%2
  # S|N because S odd and σ(X)|2N. lcm(X,S)=XD for a legal exact state.
  D=S//gcd(S,X)
  if S%19==0:why='19'
  elif gcd(X,D)>1:why='exact-oversupply'
  elif S>2*X:why='abundant'
  elif X*D>B:why='size'
  else:kept.append(h);continue
  removed[why].append(h)
 assert {k:len(v) for k,v in removed.items()}=={'odd':94,'19':5,'size':45} and removed['19']==[18,56,94,132,170] and len(kept)==44
 return kept

def groups(kept):
 packet=load('FinalNight2400/LowSeven/Low18.json.gz');assert (packet['p'],packet['e'],packet['pivot'])==(7,18,P);earlier=sorted(map(int,packet['cases']));assert len(earlier)==30 and {str(e) for e in earlier}==set(packet['cases'])
 a=load('FlashOvernight2400/Keys7low/718/certs/Closed718_h8.json');assert a['h']==8 and a['above_B'] is True
 c=one(d for d in load('GeminiFrontier/November28/Certificates.json')['Proofs'] if d['Key']==[7,18]);assert c['ProofID']=='G_h66' and c['ShardID']==ID and c['CanonicalBans']==[19] and [tuple(map(int,r)) for r in c['ExactPrefix']]==[(7,18),(P,66)]
 resid=load('FlashOvernight2400/Keys7low/718/Residual718.json');assert resid['open']==list(ASSIGNED) and (resid['shard'],resid['key'],resid['domain'],resid['closed_by_packet'])==(ID,[7,18],44,30)
 cover(kept,[earlier,[8],[66],ASSIGNED]);return earlier

def canonical():
 ref=list(csv.DictReader(io.StringIO(raw('FermatRootValuation/Results.csv').decode('ascii'))));records=[];sizes={}
 for p in ORDER:
  ecap=0;v=1
  while v*p<=B:ecap+=1;v*=p
  allowed=[(1,'exact')] if p%4==1 else []
  if p==7:allowed += [(2,'exact'),(8,'divisor')];begin=5
  elif p==3:allowed += [(2,'exact'),(4,'exact'),(8,'divisor'),(14,'divisor'),(24,'divisor')];begin=7
  else:begin=3
  for m in range(begin,ecap+2,2):
   if all(m%d for d in range(3,isqrt(m)+1,2)):allowed.append((m-1,'divisor'))
  for idx,(d,mode) in enumerate(allowed):records.append((f'P{p}_I{idx:05d}',p,d,mode))
  sizes[p]=len(allowed)
 actual=[(r['shard'],int(r['p']),int(r['d']),r['mode']) for r in ref];assert actual==records and len(records)==3072 and sizes[7]==412
 assert one(v for v in records if v[0]==ID)==(ID,7,18,'divisor') and ORDER[:ORDER.index(7)]==(19,)
 sh=one(s for s in load('TeichmullerValuation/Audit2400.json')['open_manifest'] if s['id']==ID);assert sh==dict(root=7,index=7,count=412,exponent=18,exact=False,id=ID)
 return sh

def ledger_row(d,sh):
 r=one(s for s in d['remaining_shards'] if s['id']==ID);assert all(r[k]==v for k,v in sh.items());v=r['remaining_actuals'];assert v==sorted(set(v));return set(v)

def legacy(sh):
 # Enumerate *all* actual even exponents a with 19|(a+1). This is a divisor
 # shard, not an assertion that the original shard meant a=18 alone.
 fit=set(range(18,1387,38));assert len(fit)==37 and all(7**a*sigma(7,a)<=B for a in fit) and 7**1424*sigma(7,1424)>B
 # Reapply the legacy Teichmueller price only to this root. Recheck the lone
 # exceptional pre-evening Gemini certificate, rather than assuming an open count.
 T=R/'TeichmullerValuation';sys.path.insert(0,str(T));import VerifyTeichmullerValuation2400 as tb,VerifyGeminiExponents2400 as gem
 tb.check_lemmas(7);prof=tb.Profile(7);assert tb.forbidden(7)==(19,);filtered={a for a in fit if not tb.verify_even_exponent(7,a,prof)[0]};gemini=load('TeichmullerValuation/GeminiBatchAudit2400.json');prior=filtered&{e for p,e in gemini['verified_exponents'] if p==7};assert prior=={1120} and gem.replay([(7,1120)])==[(7,1120)]
 rem=filtered-prior;stages=[]
 for f,k in [('EveningMerge/Audit.json','accepted_actuals'),('NightMerge/Audit.json','new_actuals'),('Midday/Delta.json','new_actuals')]:
  d=load(f);before=set(rem);hits={e for p,e in d[k] if p==7};rem-=hits;assert rem==ledger_row(d,sh),f;stages.append(sorted(before-rem))
 assert list(map(len,stages))==[2,11,5] and rem=={18};assert ledger_row(load('FinalSprint/Delta.json'),sh)==rem
 for stem in ('Night2400','GeminiFrontier'):
  sk=parse((R/stem/'ShardToKeys.json').read_bytes());ks=parse((R/stem/'KeyToShards.json').read_bytes());assert sk[ID]==[[7,18]] and ks['7,18']==[ID] and [s for s,v in sk.items() if [7,18] in v]==[ID]
 frozen=load('../StudyDec02/Key11x6/OpenFrontier.json');sk=frozen['ShardRemainders'];ks=frozen['KeyToShards'];inverse=defaultdict(set)
 for s,ls in sk.items():
  assert ls and len(ls)==len(set(map(tuple,ls)))
  for p,e in ls:inverse[f'{p},{e}'].add(s)
 assert {k:sorted(v) for k,v in inverse.items()}=={k:sorted(v) for k,v in ks.items()};assert sk[ID]==[[7,18]] and ks['7,18']==[ID]
 assert (len(sk),len(ks),sum(map(len,sk.values())),sum(len(v)==1 for v in sk.values()))==(frozen['open'],frozen['distinctKeys'],frozen['shardKeyEdges'],frozen['singletonShards'])==(32,39,42,26)
 # Pure what-if projection: no component status, and no public ledger write.
 changed={s:[k for k in v if k!=[7,18]] for s,v in sk.items()};assert [s for s,v in changed.items() if not v]==[ID];return stages

def main():
 assert __debug__;ap=argparse.ArgumentParser();ap.add_argument('--history',action='store_true',help='replay all 30+8+66 registered old first-axis witnesses as well');a=ap.parse_args()
 kept=domain();earlier=groups(kept);stages=legacy(canonical());
 if a.history:
  sys.path.insert(0,str(R/'Dec04Frontier2400/LowKeys'));from Replay import verify_7_history
  actual,opens,_,_=verify_7_history();assert actual==kept and opens==list(ASSIGNED)
 print(json.dumps(dict(shard=ID,mode='divisor',root_actuals_fit=37,archived_stage_removals=stages,legacy_remaining=[[7,18]],strict_tail=189,legal=kept,historical_packet=earlier,separate_history=[8,66],component_scopes=ASSIGNED,legacy_witnesses_replayed=a.history,coverage_only=True)))
if __name__=='__main__':main()
