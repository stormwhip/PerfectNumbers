"""Export explicit forests; the standalone checker need not reproduce discovery."""
from pathlib import Path
import sys,json,gzip
sys.path.insert(0,str(Path(__file__).resolve().parent));import Trees as T
X=T.X;H=X.H

def main():
 out={};labs=set()
 def walk(b,rows,t):
  if t is None:return None
  s=X.state(b,rows);f=X.forest(b,rows)
  if not f:assert t==0;return 'conflict'
  k=list(f.roots);o=list(f.owners.items());labs.update(k);labs.update(dict(o));rec=[k,o]
  if t!=0:
   q,kids=t;rec.extend([q,[[e,walk(b,rows+((q,e),),c)] for e,c in kids]])
  return rec
 for b in X.PREF:
  rr=json.loads((H/f'Trees-{b}.json').read_bytes());assert [row[:2] for row in rr]==X.PREF[b];out[b]=[[i,j,walk(b,((X.A,i),(X.Y,j)),t)] for i,j,t in rr]
 with (H/'Packet.json.gz').open('wb') as fd:
  with gzip.GzipFile(filename='',mode='wb',fileobj=fd,mtime=0) as gz:gz.write(json.dumps(out,separators=(',',':')).encode())
 print('explicit forests sealed',len(labs),'distinct labels')
if __name__=='__main__':main()
