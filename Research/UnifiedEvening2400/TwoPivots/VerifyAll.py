"""Ledger-bound default full cold replay. No selected cells or silent omissions."""
from pathlib import Path
from hashlib import sha256
from concurrent.futures import ProcessPoolExecutor
import gzip,json,sys
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));import VerifyGrid as VG
from Verify import old,p,e,s,t,B,C

def digest(x):return sha256(x).hexdigest()
def pairs(x):return sorted([list(a) for a in x])
def manifest():
 m=json.loads((H/'Ledger.json').read_bytes());assert set(m)=={'sha256','open','total','before','last_children'} and m['total']=={'19':968,'7':1517} and m['before']=={'19':91,'7':612} and set(m['open'])=={'19','7'}
 assert set(m['sha256'])=={'Plain.json.gz','Grid19.json.gz','Grid7.json.gz','GridTips.json.gz'}
 for name,d in m['sha256'].items():assert digest((H/name).read_bytes())==d,name
 return m

def rejects(f):
 try:f()
 except (ValueError,AssertionError,KeyError):return
 raise AssertionError('accepted a corrupted input')

def sabotage():
 # No forest discovery helper imported. These pass the packet bytes around the
 # frozen SHA on purpose so each targeted mathematical rejection is exercised.
 data=json.load(gzip.open(H/'Plain.json.gz'));k,n=next(iter(data['cases'].items()));i,j=map(int,k.split(','));st=C.State([(p,e),(s,i),(t,j)]);seen,prime=VG.loadbook(data);r=n['roots'];ed=n['owners'];h=n['head'];q=next(z for z in (3,5,7,11,13,17,23,29,31,37,41,43,47,53) if st.D%z)
 rejects(lambda:C.validate_forest(st,[q],[],1,prime));rejects(lambda:C.validate_forest(st,r+r[:1],ed,h,prime));rejects(lambda:VG.check({'cases':{'2,2':{'z':s,'child':{}}},'ecpp':{}},{(2,2)}));rejects(lambda:VG.check({'cases':{'2,2':{'z':7,'child':{}}},'ecpp':{}},{(2,2)}));rejects(lambda:VG.check({'cases':{'2,2':{'kind':'plain','roots':[],'owners':[],'head':1}},'ecpp':{}},{(2,2)}));
 n0=int(next(iter(data['ecpp'])));bad={'ecpp':{str(n0):[[3,0,1,0,[0,0]]]}};rejects(lambda:VG.loadbook(bad)[1](n0));print('six deliberate malformed/underweight certificates rejected',flush=True)

def run1(group):
 m=manifest();result=VG.run(group)
 if group==19:
  assert result=={(2,2),(30,2)}
  pack=json.load(gzip.open(H/'GridTips.json.gz'));result=VG.check(pack,result,partial=m['last_children'])
 expected=m['open'][str(group)];assert pairs(result)==expected,('changed projection',group);return group,len(expected),m['total'][str(group)]

if __name__=='__main__':
 if not __debug__:raise SystemExit('assertion-enabled Python required')
 if sys.argv[1:]:raise SystemExit('No subset flags: this entry point replays both complete registered overlays.')
 manifest();sabotage()
 with ProcessPoolExecutor(max_workers=2) as pool:
  for n,open_,size in pool.map(run1,(19,7)):print(f'FINAL {n}: {size-open_}/{size} cells excluded; {open_} OPEN',flush=True)
