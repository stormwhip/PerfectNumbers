"""Final frozen release: SHA-256 payload pins, no scanning for optional proofs, five firsts."""
import sys,json,hashlib,subprocess,time
from pathlib import Path
if not __debug__:raise SystemExit('requires assertions')
H=Path(__file__).resolve().parent;R=H.parents[1];m=json.loads((H/'Manifest.json').read_bytes());files={'Seventh.json','Supplement24.json','Supplement18.json','Supplement22.json','Recovered18.json','First66.json','Upper172.json','Upper178.json'};assert set(m['sha256'])==files
for n in sorted(files):assert hashlib.sha256((H/n).read_bytes()).hexdigest()==m['sha256'][n],n
for f in (172,178):
 d=json.loads((H/f'Upper{f}.json').read_bytes());k=set(map(int,d['cases']));assert sorted(set(d['domain'])-k)==m['inner_residual'][str(f)];assert len(k)=={172:13,178:20}[f]
start=time.monotonic()
for entry,args in [('Verify24.py',['--compact']),('VerifyExtras.py',[]),('VerifyFirst.py',['66']),('VerifyUpper.py',[str(H/'Upper172.json'),str(H/'Upper178.json')])]:
 subprocess.run([sys.executable,'-I','-S','-B',str(H/entry),*args],check=True)
old=[2,4,10,12,16,18,22,24,60,66,78,96,106,130,148,166,172,178,196];complete=[18,22,24,66,172];remain=sorted(set(old)-set(complete));assert m['complete_firsts']==complete and m['remaining_firsts']==remain and len(remain)==14
print('FINAL (11,6): 84/98 closed; additions',complete,'remaining',remain,'whole_key_closed=False; elapsed_seconds',round(time.monotonic()-start,3))
