"""Discovery only. Rebuild Pratt witnesses using optional sympy; no network."""
from pathlib import Path
import json,sympy
H=Path(__file__).resolve().parent
A=H.parent/'AstraFinalAfternoon2400'
old=json.loads((A/'ElevenThirteen/ForestCoverage.json').read_bytes())
inputs={k:(v['pivot'],[f for f in v['remaining'] if f%2==0]) for k,v in old.items()}
for k,v in {'11:16':{10,26},'11:48':{14,24,26,32,36},'13:6':{124,150}}.items():inputs[k]=(inputs[k][0],sorted(set(inputs[k][1])-v))
inputs.update({'7:18':(4534166740403,[2,4,6,8,12,22,28,30,36,40,42,46,58]),'7:34':(77192844961,[4,6,10,16,18,22,24,28,30]),'7:12':(16148168401,[12,42]),'19:432':(11842464881317660217,[6,12,14,16]),'19:276':(1176672733,[2,8,16,28]),'19:46':((19**47-1)//18,[6,10,12]),'19:30':(243270318891483838103593381595151809701,[2,12,18])})
inputs['31:2']=(331,[4,6,130,150,172,178,192,222,240,250,280,282])
certs={}
def make(n):
    n=int(n)
    if n<10000 or str(n) in certs:return
    fs=sympy.factorint(n-1); g=next(g for g in range(2,2000) if all(pow(g,(n-1)//int(u),n)!=1 for u in fs));certs[str(n)]=[g,[[int(u),int(k)] for u,k in fs.items()]]
    for u in fs:make(u)
for _,(t,_) in inputs.items():make(t)
(H/'PivotInputs.json').write_text(json.dumps({'subjects':inputs,'pratt':certs},indent=1)+'\n')
