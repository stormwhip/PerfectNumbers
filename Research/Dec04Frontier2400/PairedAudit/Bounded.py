"""Independently replay all frozen bounded-position packets affordable at the specified K."""
import sys,json,gzip
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from Interior import check,G

def one(f):
 k,b,i,j,rows=json.loads(gzip.decompress(f.read_bytes()));assert f.name==f'{b}-{i:03d}-{j:03d}-K{k}.json.gz';return (b,i,j),check(b,i,j,rows,k)

def inventory(K):
 from hashlib import sha256
 seen=set()
 for name,digest in json.loads((G.parent/'BoundedList.json').read_bytes()):
  assert Path(name).name==name and name not in seen;seen.add(name)
  if int(name.split('-K')[1].split('.')[0])<=K:
   f=G.parent/'Bounded'/name;assert sha256(gzip.decompress(f.read_bytes())).hexdigest()==digest;yield f

def run(K,workers=2):
 fs=list(inventory(K));assert fs
 with ProcessPoolExecutor(max_workers=workers) as pool:res=list(pool.map(one,fs))
 pos=sorted({ij for ij,_ in res});print(json.dumps(dict(packets=len(fs),K=K,positions=pos,windows=sum(sum(v[:1]) for _,v in res))));return pos
if __name__=='__main__':run(int(sys.argv[1]),*map(int,sys.argv[2:]))
