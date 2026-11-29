"""Discover/package the finite proof DAG for 19^276. Coverage is reconstructed on replay.
Only strict positive forests, certified overabundance leaves, and explicit open
nodes survive in the deliverable; the local search files are not trusted.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json,gzip,sys,os
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H.parent/'B'));from Discover18 import certify
from Abundancy import bans
T=1176672733;Q=90938047640154004421283567941471211810894981635972737129272047925640491256883059096525979990283681579529;U=244980869729503357305949
if __name__=='__main__':
    ss={};trees=[];opens=[]
    for dr in ['Scratch','Intense','Partitions','Deep','Final','Final2','Final3','Final4']:
        for p in (H/dr).glob('*.json'):
            d=json.loads(p.read_bytes());rs=tuple(map(tuple,d['rows']));
            if rs[0]!=(19,276):continue
            old=ss.get(rs)
            if old is None or old.get('floor',0)<d.get('floor',0):ss[rs]=d
    # Stop at a successful upper node; open branches only explicitly named.
    for rs,d in sorted(ss.items(),key=lambda x:len(x[0])):
        if any(list(rs[:len(tr['rows'])])==list(map(tuple,tr['rows'])) for tr in trees):continue
        abundant=d.get('abundant') or (d.get('floor',0)<2400 and bans(d) is None)
        if abundant:trees.append({'rows':d['rows'],'roots':d['roots'],'abundant':True});continue
        if d.get('floor',0)>=2400:trees.append({k:d[k] for k in ['rows','roots','owners','head','floor']}|{'bad':d.get('bad') or []})
    needs={n for d in trees for n in set(d['roots'])|{q for q,e in d['rows']}|{c for c,p in d.get('owners',[])} if n>=2**64};print('trees',len(trees),'subjects',len(needs),flush=True)
    book={};cache=H/'Extra276.json';tmp=json.loads(cache.read_bytes()) if cache.exists() else {};book.update(tmp)
    for file in (H/'States.json.gz',):book.update(json.loads(gzip.decompress(file.read_bytes()))['ecpp'])
    old=json.loads(Path(os.environ['OPN_ECPP_CACHE']).read_bytes());book.update({str(q):old[str(q)] for q in needs if str(q) in old});missing=sorted(needs-set(map(int,book)));print('still need',len(missing),flush=True)
    def one(q):return certify([q])
    with ThreadPoolExecutor(max_workers=3) as pool:
        for d in pool.map(one,missing):tmp.update(d);book.update(d);cache.write_text(json.dumps(tmp,separators=(',',':')))
    out={'key':[19,276],'trees':trees,'ecpp':{str(q):book[str(q)] for q in sorted(needs)}};(H/'Tree276.json.gz').write_bytes(gzip.compress(json.dumps(out,separators=(',',':')).encode(),mtime=0))
