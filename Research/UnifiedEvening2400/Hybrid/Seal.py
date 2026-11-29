"""Extract ECPP subjects only; optional discovery tool. Replay does not read caches."""
import sys,json,gzip,os
from pathlib import Path
H=Path(__file__).resolve().parent;B=H.parent/'B';sys.path.insert(0,str(B));from Discover18 import certify
DUMP=Path(os.environ['OPN_ECPP_CACHE'])
KEY=int(os.environ.get('SEAL_ROOT',19))
if __name__=='__main__':
    paths=[p for d in ('Scratch','Intense') for p in (H/d).glob('*.json') if json.loads(p.read_bytes()).get('floor',0)>=2400 and json.loads(p.read_bytes()).get('rows',[[0]])[0][0]==KEY]; unique={tuple(map(tuple,tr['rows'])):tr for tr in (json.loads(p.read_bytes()) for p in paths)};data=[unique[k] for k in sorted(unique)];
    for tr in data:
        if 'inherit' in tr:
            donor=H.parents[1]/'AstraFinalAfternoon2400/Overnight31Two/Work'/tr['inherit'];tr['owners']=json.loads(donor.read_bytes())['owners']+tr['owners']
    need={z for tr in data for z in set(tr['roots'])|{c for c,p in tr['owners']}|{q for q,h in tr['rows']} if z>=2**64};old=json.loads(DUMP.read_bytes());rows={str(z):old[str(z)] for z in need if str(z) in old}; missing=sorted(need-set(map(int,rows)));print('trees',len(data),'borrowed',len(rows),'new',len(missing),'maxdigits',max([len(str(z)) for z in missing]+[0]),flush=True)
    cachefile=H/f'AddedChains{KEY}.json'
    for path in [H.parents[1]/'AstraFinalAfternoon2400/Overnight31Two/EcppGen.json',H/'AddedChains.json',H/'AddedChains2.json',cachefile]:
        if path.exists():rows.update({k:v for k,v in json.loads(path.read_bytes()).items() if int(k) in missing});missing=sorted(need-set(map(int,rows)))
    delta=json.loads(cachefile.read_bytes()) if cachefile.exists() else {}
    for z in missing:
        vals=certify([z]);rows.update(vals);delta.update(vals);cachefile.write_text(json.dumps(delta,separators=(',',':')))
    out={'trees':data,'ecpp':rows};(H/f'StatesV2-{KEY}.json.gz').write_bytes(gzip.compress(json.dumps(out,separators=(',',':')).encode(),mtime=0));print('written',len(data),len(rows))
