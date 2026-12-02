"""Offline replay of exactly the new seventh branch, plus hash-bound archived siblings."""
import json,hashlib,sys,argparse,time
from pathlib import Path
if not __debug__:raise SystemExit('requires assertions')
H=Path(__file__).resolve().parent; R=H.parents[1];sys.path.insert(0,str(R/'Research/Key11x6')); import Verify as V
V.bind(R);P=1249563624711317169570468747276672763279080661651
p=argparse.ArgumentParser();p.add_argument('--all',action='store_true');p.add_argument('--compact',action='store_true');a=p.parse_args();t=time.monotonic()
oldpath=R/'Research/Key11x6/Stage2/F24Only6.json';data=oldpath.read_bytes().replace(b'\r\n',b'\n');assert hashlib.sha256(data).hexdigest()=='969cb84265e4562fd94cab162c334642ab2873bf20d08f6ff7fb2be460370ccc';old=json.loads(data);new=json.loads((H/'Seventh.json').read_bytes());rows=[(11,6),(45319,24)];pr=ab=();dom,tail=V.independent_dom(rows,P,pr,ab);assert dom==[4,6,10,12,16,18,22] and tail==47
ck=V.Verify(new['pocklington'],new['ecpp']);assert ck.prim.prime(P);res=ck.verify(rows+[(P,6)],pr,ab,new['proof']);assert res['floor']>=2400
print('new P^6 strict forest',res,flush=True)
if a.all or a.compact:
 if a.compact:
  compact=json.loads((H/'Supplement24.json').read_bytes());assert set(compact['cases'])=={'4'};old['proof']['child'].update(compact['cases']);old['ecpp'].update(compact['ecpp'])
 # Originally a partial domain, now an ordinary complete split: no partial flag.
 old['proof']['child']['6']=new['proof'];old['ecpp'].update(new['ecpp']);old['pocklington'].update(new['pocklington']);whole=V.Verify(old['pocklington'],old['ecpp']).verify(rows,pr,ab,old['proof']);assert whole['open']==[];print('complete f24',json.dumps(whole),flush=True)
print('elapsed_seconds',round(time.monotonic()-t,3))
