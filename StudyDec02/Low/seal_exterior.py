"""PARI discovery-only sealer for the exterior-Euler graph; no acceptance here."""
from pathlib import Path
import gzip,json,sys,subprocess
H=Path(__file__).resolve().parent;R=H.parents[1];sys.set_int_max_str_digits(0)
d=json.loads(Path(sys.argv[1]).read_bytes());c=d['cert'];ss=set(c['roots'])|set(dict(c['owners']));book={}
for path in [*(R/'Research/CrossKeys2400').glob('*.json.gz'),*H.glob('*.json.gz'),R/'StudyDec02/Main18/Packet.json.gz']:
    b=json.load(gzip.open(path)).get('ecpp',{});book.update({str(p):b[str(p)] for p in ss if str(p) in b})
for z in sorted(ss):
    if z<2**64 or str(z) in book:continue
    v=subprocess.run([sys.argv[2],'-fq'],input=f'default(parisizemax,1500000000)\nprint(primecert({z}))\n',capture_output=True,text=True,check=True);book[str(z)]=json.loads(v.stdout.strip());assert book[str(z)]
(H/'Exterior.json.gz').write_bytes(gzip.compress(json.dumps({k:d[k] for k in ('rows','absent','ordinary_only','cert')}|{'ecpp':book}).encode(),mtime=0))
