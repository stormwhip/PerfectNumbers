"""Package already strict f18/f22 transfer cases; --gp needed for discovery only."""
from Scout import *
import argparse,subprocess
p=argparse.ArgumentParser();p.add_argument('f',type=int);p.add_argument('--gp',required=True);a=p.parse_args();f=a.f;path=R/f'Research/Key11x6/Stage2/F{f}Split0.json';old=json.loads(path.read_bytes());pr=V.V.load_banks();bank=set(pr.ecpp)|set(pr.pock)|set(map(int,old['ecpp']))|set(map(int,old['pocklington']));cases={};book={};out=H/f'Supplement{f}.json'
if out.exists():book=json.loads(out.read_bytes())['ecpp']
for file in H.glob(f'Transfer{f}_*.json'):
 d=json.loads(file.read_bytes());k=d['rows'][-1][1];c=d['cert'];
 if c['floor']<2400:continue
 cases[str(k)]=c
 for q in {*c['roots'],*(t for t,z in c['owners'])}:
  if q<2**64 or q in bank or str(q) in book:continue
  res=subprocess.run([a.gp,'-fq'],input=f'default(parisizemax,1000000000)\nprint(primecert({q}))\n',capture_output=True,text=True,check=True);book[str(q)]=json.loads(res.stdout.strip());assert book[str(q)]
 print('sealed',f,k,len(book),flush=True)
out.write_text(json.dumps(dict(f=f,ecpp=book,cases=cases))+'\n')
