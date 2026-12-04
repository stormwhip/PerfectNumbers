"""Freeze each used named prime certificate and its dependencies; independent of network."""
import json,gzip,hashlib,sys
from pathlib import Path
H=Path(__file__).resolve().parent;R=H.parents[1];hi=H.parent/'HighNext';d=json.loads((H/'Book.json').read_bytes());j=json.loads((hi/'F42.json').read_bytes());pm=json.loads((hi/'Prime.json').read_bytes());a=R/'FlashOvernight2400/Keys7low';reg=pm['ecpp']|json.loads(gzip.decompress((a/'ecpp718.json.gz').read_bytes()))|json.loads((a/'718/certs/Closed718_h8.json').read_bytes())['ecpp']|json.loads((a/'718/certs/ecpp718_new.json').read_bytes());pock=pm['pock']|d['pock'];sys.path.insert(0,str(R/'ProofTreeV22'));from BigPrime import certify_ecpp,prime64
certs={};proofs={};known=set()
def prime(z):
 if z<2**64:return prime64(z)
 if z in known:return True
 k=str(z)
 if k in reg:chain=reg[k]
 elif k in pock:
  rows=pock[k];assert all(prime(q) for q,e,a in rows);proofs[k]=rows;known.add(z);return True
 else:
  name=R/'NightOrder/ECPP'/(hashlib.sha256(k.encode()).hexdigest()[:24]+'.json.gz');
  if not name.exists():return False
  chain=json.loads(gzip.decompress(name.read_bytes()))
 assert certify_ecpp(z,chain);certs[k]=chain;known.add(z);return True
p=4534166740403;cut=2*p**32-1;m={};
for key,vals in d['memo'].items():
 z,e=map(int,key.split());v=sorted(x for x in vals if x<cut and x not in (7,19,2,p) and prime(x));m[key]=v
for c,z in j['edges']:assert prime(c)
(H/'Packet.json').write_text(json.dumps(dict(edges=j['edges'],memo=m,pock=proofs,ecpp=certs),separators=(',',':'))+'\n');print(len(m),len(certs),len(proofs))
