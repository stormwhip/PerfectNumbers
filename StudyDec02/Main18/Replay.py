"""Independent cold replay: python -I -S -B StudyDec02/Main18/Replay.py [--old]."""
import sys,math,gzip,json,hashlib
from pathlib import Path
from functools import cache
H=Path(__file__).resolve().parent;R=H.parents[1];C=R/'Research/CrossKeys2400';sys.path.insert(0,str(C));import Verify as V
if not __debug__:raise RuntimeError('requires assertions')
sys.set_int_max_str_digits(0);V.bind(R);B=10**2400;T=6115909044841454629;Z=24971188701246393499693;U=3349427;K=(11,18);data=(H/'Packet.json.gz').read_bytes();d=json.loads(gzip.decompress(data));book=d['ecpp'];used=set();leaves=[]
@cache
def prime(q):
 assert type(q)==int and q>2;n=q
 if n>=2**64:
  used.add(str(n));chain=book[str(n)];assert chain
  for row in chain:
   assert row[0]==n;n=V.PrimeCheck.level(*row);assert V.C.pc.level(*row)==n
 assert V.PrimeCheck.prime64(n) and V.C.pc.prime64(n);return True
rs=d['factors8'];assert len(set(rs))==len(rs) and all(prime(q) for q in rs);assert math.prod(rs)*3==V.sigma(T,8);assert V.sigma(*K)==T and prime(T)
def walk(rows,t):
 st=V.C.State(rows);assert not st.conflict and all(prime(q) for q,a in rows)
 if t['method']=='joint_fixed':
  assert t=={'method':'joint_fixed'} and st.fixed_euler and rows[:2]==[K,(T,30)] and rows[2][0]==U;sys.path.insert(0,str(H));import Joint
  S=math.prod(V.sigma(q,a)for q,a in rows);dt=30-V.value(S,T);dz=rows[2][1]-V.value(S,U);assert dt>0 and dz>0;wt=2 if rows[2][1]==60 else 8;Joint.V.bind(R);loss,n=Joint.joint(dt,dz,wt);assert loss==1
  # For every remaining (ordinary) p^a, price p^a against the square of both supplied prime powers. Each distinct loss is paid at most once.
  w=st.X*T**(2*dt)*U**(wt*dz)*loss.denominator//loss.numerator;assert w>B;leaves.append(V.floor10(w));return True
 if t['method']=='ordinary35':
  assert set(t)=={'method'} and st.fixed_euler and st.D%15==0 and not {3,5,13}&set(st.rows);assert V.sigma(3,2)==13
  for aa in [rows+[(3,4),(5,2)],rows+[(3,2),(5,2),(13,2)]]:assert math.prod(V.sigma(q,a) for q,a in aa)>2*math.prod(q**a for q,a in aa)
  return True
 if t['method'] in ('no5leaf','no5forest'):
  assert set(t)==({'method','roots','head','floor'} if t['method']=='no5leaf' else {'method','roots','owners','head','floor'}) and st.fixed_euler and st.D%3==0 and st.D%5 and not {3,5,13}&set(st.rows)
  for aa in [rows+[(3,4),(5,2)],rows+[(3,2),(5,2),(13,2)]]:assert math.prod(V.sigma(q,a) for q,a in aa)>2*math.prod(q**a for q,a in aa)
  assert V.sigma(3,2)==13; absent=V.C.State(rows,absent=(5,));assert not absent.conflict;r=t['roots'];o=t.get('owners',[]);h=t['head'];V.C.validate_forest(absent,r,o,h,prime);sys.path.insert(0,str(H));from EvenForest import fixed
  w=V.C.Forest(absent,r,o,h).lower()[0];assert w==fixed(rows,r,o,h,(5,))>B and V.floor10(w)==t['floor'];leaves.append(t['floor']);return True
 if t['method']=='forest':
  from PivotCheck import exact_leaf
  assert set(t)=={'method','roots','owners','head','floor'};r=t['roots'];o=t['owners'];h=t['head'];V.C.validate_forest(st,r,o,h,prime);w=V.C.Forest(st,r,o,h).lower()[0];assert w==exact_leaf(rows,r,o,h)>B and V.floor10(w)==t['floor'];leaves.append(t['floor']);return True
 if t['method']=='five':
  assert set(t)=={'method'} and st.D%5==0 and 3 not in st.rows and st.D%3==0;assert 13 not in st.rows
  # Any Euler base is 1 mod 4: v3 is even. At 2, sigma(3^2)=13 is compulsory; at >=4 we only use 3^4. Monotonicity of sigma(p^a)/p^a.
  for a,more in [(2,[(13,1)]),(4,[])]:
   aa=rows+[(3,a),(5,1),(79,1),(109,1)]+more;assert len(dict(aa))==len(aa) and all(prime(q) for q,b in aa) and st.D%79==st.D%109==0 and V.sigma(3,2)==13
   assert math.prod(V.sigma(p,b) for p,b in aa)>2*math.prod(p**b for p,b in aa)
  return True
 if t['method']=='leaf':
  assert set(t)=={'method','roots','floor','head'};r=t['roots'];h=t['head'];V.C.validate_forest(st,r,[],h,prime);w=V.C.Forest(st,r,[],h).lower()[0];assert w==V.independent_leaf(rows,r,h)>B and V.floor10(w)==t['floor'];leaves.append(t['floor']);return True
 assert t['method'] in ('split','partial') and set(t)=={'method','pivot','cases','tail'};q=t['pivot'];assert prime(q);ds,tail=V.children(rows,q);cs=t['cases'];assert tail==t['tail'] and set(map(int,cs))<=set(ds)
 for a,sub in cs.items():assert walk(rows+[(q,int(a))],sub) is True
 if t['method']=='partial':assert len(cs)<len(ds);return sorted(set(ds)-set(map(int,cs)))
 assert set(ds)==set(map(int,cs));return True
seen=set();result=[];oldop={};prior=json.loads((R/'Research/AstraFinalAfternoon2400/ElevenThirteen/ForestCoverage.json').read_bytes())['11:18'];
for f,expected in [(8,{1,4}),(30,{4,6,22,24,46,60})]:
 path=C/f'Fiber{f:02d}Partial11x18.json.gz';raw=path.read_bytes();digest=hashlib.sha256(raw).hexdigest();receipt=json.loads((C/'ReplayPartial08And30x11x18.json').read_bytes());entry=next(e for e in receipt['records'] if e['sha256']==digest);assert digest==entry['sha256'];p=json.loads(gzip.decompress(raw));s=p['claims'][str(f)];assert s['pivot']==(Z if f==8 else U);ds,ta=V.children([K,(T,f)],s['pivot']);assert ds==s['domain'] and ta==s['tail'] and set(ds)-set(map(int,s['cases']))==expected
 if '--old' in sys.argv:V.check_packet(p,prior,True)
 oldop[f]=expected
for f,k,tree in d['records']:
 assert k in oldop[f] and (f,k,tree['pivot']) not in seen;seen.add((f,k,tree['pivot']));ans=walk([K,(T,f),((Z if f==8 else U),k)],tree);left=[] if ans is True else ans;result.append(dict(f=f,second=k,pivot=tree['pivot'],closed=sorted(map(int,tree['cases'])),remaining=left,full=ans is True))
assert set(book)==used; print(json.dumps(dict(status='VERIFIED_CONDITIONAL',sha256=hashlib.sha256(data).hexdigest(),full_second=[[r['f'],r['second']] for r in result if r['full']],second_remaining={f:sorted(oldop[f]-{r['second']for r in result if r['full'] and r['f']==f}) for f in oldop},axes=result,leaves=len(leaves),min_floor=min(leaves),prime_chains=len(used),cold_old='--old' in sys.argv),indent=2))
