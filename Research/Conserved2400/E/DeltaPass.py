"""Verify generated but not yet frozen axis rows only; acceptance still uses standalone shared arithmetic checker."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).parent));import GrowCheck as G
H=Path(__file__).parent
if __name__=='__main__':
 G.configure('NextBank.json','NextChains.json');f=int(sys.argv[1]);init=json.loads((H/'CertifiedRest.json').read_bytes());xs={int(p.stem.split('-')[-1]) for p in H.glob(f'Growth-{f}-*.json')};known=set(init[str(f)])
 for logfile in ('RestPassB.txt','RestPassC.txt','RestPassD.txt'):
  if (H/logfile).exists():
   for line in (H/logfile).read_text(encoding='utf-8-sig').splitlines():
    t=line.split();
    if len(t)>5 and t[:3]==['GROW','PASS',str(f)]:known.add(int(t[3]))
 for k in sorted(xs-known):G.verify(f,k)
