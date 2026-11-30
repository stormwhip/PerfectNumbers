from pathlib import Path
import json,sys,subprocess
from functools import cache
H=Path(__file__).resolve().parent
@cache
def roots():return json.loads((H/'LeafRoots.json').read_bytes())
@cache
def book():return json.loads((H/'LeafEcpp.json').read_bytes())
if __name__=='__main__':
    gp='Research/DualKeyBreakthrough2400/B/Tools/usr/bin/gp';ps=sorted({p for v in roots().values() for p in v if p>=2**64});print('signing',len(ps),max(map(lambda p:len(str(p)),ps)),flush=True);cmd='default(parisizemax,1000000000);\n'+''.join(f'print(primecert({p}));\n' for p in ps);r=subprocess.run(['wsl','--exec',gp,'-fq'],input=cmd,capture_output=True,text=True,check=True);b=[json.loads(x) for x in r.stdout.splitlines() if x.startswith('[[')];assert len(b)==len(ps),(len(ps),len(b),r.stderr);(H/'LeafEcpp.json').write_text(json.dumps({str(z[0][0]):z for z in b},separators=(',',':'))+'\n',encoding='utf8')
