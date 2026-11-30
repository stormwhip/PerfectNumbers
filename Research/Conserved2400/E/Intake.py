"""Freeze positive rows from computed independent pass logs. Verify membership and subsequent replay using CertifiedRest. No raw discovery-only score may enter."""
from pathlib import Path
import json
H=Path(__file__).resolve().parent
if __name__=='__main__':
 doc={str(f):set() for f in (1,16,22,712)}
 for suf in 'ABCDEFG':
  p=H/f'RestPass{suf}.txt'
  if p.exists():
   for l in p.read_text(encoding='utf-8-sig').splitlines():
    t=l.split()
    if len(t)==7 and t[:2]==['GROW','PASS'] and t[2] in doc:doc[t[2]].add(int(t[3]))
 for suf in 'AB':
  p=H/f'SingleGrowPass{suf}.txt'
  for l in p.read_text(encoding='utf-8-sig').splitlines():
   t=l.split()
   if len(t)==6 and t[:3]==['PASS','j6','v3']:doc['712'].add(int(t[3]))
 for f,ks in doc.items():assert all((H/f'Growth-{f}-{k}.json').is_file() for k in ks)
 out={f:sorted(ks) for f,ks in doc.items()};(H/'CertifiedRest.json').write_text(json.dumps(out,indent=1)+'\n');print({f:len(ks) for f,ks in out.items()})
