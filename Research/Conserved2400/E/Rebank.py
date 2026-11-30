"""Discovery only, merges genuine distinct certified candidates into separate next-wave inputs, never overwrites f24 bank. Final verifier retests all labels; incomplete ECM factorizations are harmless."""
import re,json,sys
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));import Capture
if __name__=='__main__':
 d=json.loads((H/'Factors.json').read_bytes())|json.loads((H/'SixBank.json').read_bytes());ee=sorted(H.glob('ECM-*.txt'))
 for p in ee:
  _,q,k,b=p.stem.split('-');key=q+':'+k
  if key not in d:continue
  text=p.read_text();d[key]=sorted(set(d[key])|set(map(int,re.findall(r'(?:Found prime factor of \d+ digits: |Prime cofactor )(\d+)',text))))
 (H/'NextBank.json').write_text(json.dumps(d,indent=1)+'\n');ps=sorted({p for fs in d.values() for p in fs if p>=2**64});gp='./Research/Conserved2400/E/Discovery/pkg/usr/bin/gp-2.17';cmd='default(parisizemax,1000000000);\n'+''.join('print(primecert(%d));\n'%p for p in ps);r=Capture.subprocess.run(['wsl','-d','Ubuntu','--',gp,'-fq'],input=cmd,capture_output=True,text=True,encoding='ascii',errors='replace',check=True);rows=[json.loads(x) for x in r.stdout.splitlines() if x.startswith('[[')];assert len(rows)==len(ps);(H/'NextChains.json').write_text(json.dumps({str(a[0][0]):a for a in rows},separators=(',',':'))+'\n');print('WITNESSES',len(ps),flush=True)
