"""Discovery/only. Generate proof hints offline-checked by Recheck.prime."""
import json,sys,subprocess
from pathlib import Path
H=Path(__file__).resolve().parent
if __name__=='__main__':
 data=json.loads((H/'Factors.json').read_bytes());ps=sorted({q for fs in data.values() for q in fs if q>=2**64});gp='./Research/Conserved2400/E/Discovery/pkg/usr/bin/gp-2.17';cmd='default(parisizemax,1000000000);\n'+''.join('print(primecert(%d));\n'%p for p in ps)
 r=subprocess.run(['wsl','-d','Ubuntu','--',gp,'-fq'],input=cmd,capture_output=True,text=True,encoding='ascii',errors='replace',check=True);rows=[json.loads(s) for s in r.stdout.splitlines() if s.startswith('[[')];print(len(rows),len(ps),flush=True);assert len(rows)==len(ps);(H/'Chains.json').write_text(json.dumps({str(c[0][0]):c for c in rows},separators=(',',':'))+'\n')
