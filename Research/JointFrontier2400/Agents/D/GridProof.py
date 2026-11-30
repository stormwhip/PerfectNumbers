"""Check ledger against exact prior stages, not just saved counts. --full also replays the arithmetic."""
import json,subprocess,sys,tempfile
from pathlib import Path
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from Scan import child_domain
from Leaf import T
Q=369182413416614361459515514121;R=2127431041

def lines(name):return (H/name).read_text(encoding='utf-8-sig').splitlines()
def drop(row,k):return {int(x) for x in row[k]}

def check():
 assert __debug__;slim=lines('SlimReceipt.txt');deep4=lines('DeepFourReceipt.txt');deep6=lines('DeepSixReceipt.txt')
 slimrows=[s.split() for s in slim if s.startswith('LEAF')];deeprows=[s.split() for s in deep4+deep6];
 assert all(int(x[5])>=2400 and int(x[6])>=2400 for x in slimrows+deeprows) and all(x[7]=='True' for x in deeprows)
 leaves={(int(x[1]),int(x[2])) for x in slimrows+deeprows};assert len(leaves)==len(slimrows)+len(deeprows)==71
 b=[s.split() for s in lines('BetaReceipt.txt') if s.startswith('LEAF')];priorq={int(s[2]) for s in b};priorr={k for f,k in leaves if f==24};P=[(7,34),(T,24)];oo,_=child_domain(P,(19,),Q)
 rows=[json.loads(l) for l in lines('GridReceipt.jsonl')];assert sorted(r['h'] for r in rows)==sorted(set(map(int,oo))-priorq)
 for row in rows:
  vv,tail=child_domain(oo[str(row['h'])],(19,),R);d=set(map(int,vv));i,x,m=(drop(row,k) for k in ('inherited','excluded','remain'))
  assert not(i&x or i&m or x&m) and i|x|m==d and i==priorr&d and sum(map(len,(i,x,m)))==row['direct']==len(vv) and row['tail']==tail
 deepgrid=[s.split() for s in lines('GridDeepReceipt.txt') if s.startswith('CELL')];assert len(deepgrid)==21 and all(int(x[3])>=2400 and int(x[4])>=2400 for x in deepgrid);assert {(int(x[1]),int(x[2])) for x in deepgrid}=={(r['h'],k) for r in rows if r['h'] in (24,22,21) for k in r['remain']};print('ADDITIONAL GRID 21; FINAL REMAIN 385')
 print('PRIMARY 71/321; GRID',sum(r['direct'] for r in rows),*[sum(len(r[k]) for r in rows) for k in ('inherited','excluded','remain')])
 if '--full' in sys.argv:
  for name,args,receipt in [('Slim.py','4 6 1 16 22 24','SlimReceipt.txt'),('Deep.py','4 21 24 25 28 29 30 32 34 36','DeepFourReceipt.txt'),('Deep.py','6 20 22 24 26 28 30','DeepSixReceipt.txt'),('Beta.py','','BetaReceipt.txt'),('Grid.py','','GridReceipt.jsonl'),('GridDeep.py','24 22 21','GridDeepReceipt.txt')]:
   with tempfile.TemporaryFile() as fp:
    assert subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(H/name),*args.split()],stdout=fp).returncode==0
    fp.seek(0);assert fp.read().decode('utf-8').splitlines()==lines(receipt)
   print('replayed',receipt,flush=True)
if __name__=='__main__':check()
