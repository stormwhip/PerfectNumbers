"""Optional WSL PARI ECPP acquisition; validated by cold checker; no installed library required."""
import json,subprocess,sys
from pathlib import Path
H=Path(__file__).resolve().parent; w=H/'Work'; target=H/'Generated.json';book=json.loads(target.read_text()) if target.exists() else {};pock=json.loads((H/'Pock.json').read_text()) if (H/'Pock.json').exists() else {}
needs=set(json.loads((H/'Prove.json').read_text()));
if (H/'DeepProve.json').exists():needs.update(json.loads((H/'DeepProve.json').read_text()))
for fs in json.loads((H/'FactorHints.json').read_text()).values():needs.update(fs)
for n in sorted(needs):
    if n.bit_length()>1190 or str(n) in book or str(n) in pock:continue
    if any(pow(a,n-1,n)!=1 for a in (2,3,5)):continue
    try:
        out=subprocess.run([str(w/'pari/usr/bin/gp'),'-fq','-s','256M'],input=f'print(primecert({n}))\n'.encode(),capture_output=True,timeout=50,check=True);marks=json.loads(out.stdout)
        if isinstance(marks,list) and marks and marks[0][0]==n:book[str(n)]=marks;target.write_text(json.dumps(book,separators=(',',':')))
    except (ValueError,subprocess.SubprocessError):pass
print('ECPP acquired',len(book),flush=True)
