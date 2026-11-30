"""Read-only validation of phase-2 cells. --build is the only mode that writes a manifest."""
from pathlib import Path
import sys,json,argparse
sys.path.insert(0,str(Path(__file__).resolve().parent));from Support import *

def assemble():
 base=json.loads((H/'Result.json').read_bytes());dom=base['left'];assert len(dom)==len(set(dom))==402;selected={};counts={};fees={};ordered=['ECGrid.json','ECPlusGrid.json','EmitGrid.json','EmitPlusGrid.json','SupportAll.json','SupportPilot.json','CubeemitPilot.json','Cubeemit.json','Cubeemitplus.json','Pricesemit.json','Pricesemitplus.json','TailSweep.json'];modes=['ec','ecplus','emit','emitplus','cube','cube','cubeemit','cubeemit','cubeemitplus','priceemit','priceemitplus','tail']
 ordered+=['TraceGrid.json','Plain.json'];modes+=['trace','plaintrace']
 for file in sorted(HERE.glob('LoopGrid*.json')):ordered.append(file.name);modes.append('loop'+file.stem[8:])
 for file in sorted(HERE.glob('Split_emit*.json')):ordered.append(file.name);modes.append('tail')
 for f,k in zip(ordered,modes):
  path=HERE/f
  if not path.exists():continue
  d=json.loads(path.read_bytes());assert set(d)<=set(dom);wins=0
  for n,row in d.items():
   if k in ('cube','cubeemit','cubeemitplus'):
    assert len(row)==16;good=all(v[0]!='open' for v in row.values());g=min([a[1] for a in row.values() if a[0]=='cut'] or [2400])
   elif k=='tail':good=row['win'];g=row.get('floor',2400)
   else:good=row[0]!='open';g=row[1] if row[1] is not None else 2400
   if good:wins+=1;selected.setdefault(n,[k,f]);
   if n in fees:fees[n]=max(fees[n],g)
   else:fees[n]=g
  counts[f]=[len(d),wins]
 live=sorted(set(dom)-set(selected),key=lambda n:(-fees.get(n,0),list(map(int,n.split(',')))));axes=lambda ns:[set(int(n.split(',')[j]) for n in ns) for j in range(2)];prior=axes(dom);cur=axes(live)
 return {'frozen_136_sha256':'527e9d1fb2fcb86cb5e3b0140e699ffa664120da92d622c6405027f530fff2a7','domain':402,'closed':selected,'left':live,'cleared_axes':[sorted(a-b) for a,b in zip(prior,cur)],'counts':counts}

@cache
def verifytariff():
 from Tariff import table
 assert table()==json.loads((HERE/'TariffTable.json').read_bytes())

def check(n,mode,filename):
 if mode in ('ec','ecplus','emit','emitplus','trace'):assert supported(n,[],[],mode=mode,refine=True)[0]!='open'
 elif mode=='plaintrace' or mode.startswith('loop'):assert supported(n,[],[],mode='trace' if mode=='plaintrace' else mode,refine=True,plain=True)[0]!='open'
 elif mode=='cube':assert all(r[0]!='open' for r in sweep(n).values())
 elif mode in ('cubeemit','cubeemitplus'):
  from CubeBatch import cube
  assert all(r[0]!='open' for r in cube(n,mode[4:]).values())
 elif mode in ('priceemit','priceemitplus'):
  from PriceGrid import RATE
  verifytariff();assert supported(n,[],[],mode=mode[5:],refine=True,tariffs=RATE)[0]!='open'
 elif mode=='tail':
  from SplitDeep import trial,failed
  tree=json.loads((HERE/filename).read_bytes())[n]['tree'];assert failed(tree)==0
  def walk(tr,extra):
   got=trial(n,tr['pivot'],extra,tr['mode'],tr['head']);assert json.loads(json.dumps(got))=={k:v for k,v in tr.items() if k!='children'};needed={f for f,r in tr['leaves'].items() if r[0]=='open'};assert needed==set(tr['children'])
   for f,kid in tr['children'].items():walk(kid,(*extra,(tr['pivot'],int(f))))
  walk(tree,())
 else:raise ValueError(mode)
if __name__=='__main__':
 assert __debug__;sys.set_int_max_str_digits(0);arg=argparse.ArgumentParser();arg.add_argument('--build',action='store_true');arg.add_argument('--file',default='Delta1.json');arg.add_argument('names',nargs='*');a=arg.parse_args();out=HERE/a.file
 if a.build:
  d=assemble();out.write_text(json.dumps(d,indent=1));print('NEW',len(d['closed']),'live',len(d['left']),d['counts'],d['cleared_axes'])
 else:
  from hashlib import sha256
  d=json.loads(out.read_bytes());assert sha256((H/'Result.json').read_bytes()).hexdigest()==d['frozen_136_sha256'];dom=set(json.loads((H/'Result.json').read_bytes())['left']);assert set(d['closed']).isdisjoint(d['left']) and set(d['closed'])|set(d['left'])==dom
  for n in a.names or d['closed']:check(n,*d['closed'][n]);print('PASS',n,d['closed'][n][0],flush=True)
  print('PASS',len(a.names or d['closed']),len(d['left']))
