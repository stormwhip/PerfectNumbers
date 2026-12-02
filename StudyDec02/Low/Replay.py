"""Cold exact packet union at (11,18); imported checker also validates both prime paths."""
import gzip,hashlib,json,sys,time
from pathlib import Path
H=Path(__file__).resolve().parent;R=H.parents[1];sys.path.insert(0,str(R/'Research/CrossKeys2400'));import Verify as V
if not __debug__:raise RuntimeError('assertions required')
sys.set_int_max_str_digits(0);V.bind(R);old=json.loads((R/'Research/AstraFinalAfternoon2400/ElevenThirteen/ForestCoverage.json').read_bytes())['11:18']
def main(paths):
    t=time.process_time();w=time.monotonic();out={};wholes=set();cells={}
    for path in paths:
        raw=path.read_bytes();doc=json.loads(gzip.decompress(raw));assert doc['key']==[11,18];ans=V.check_packet(doc,old,allow_partial=True);tab={}
        for f,b in ans['proofs'].items():
            if f in ans['new_complete']:
                assert f not in wholes;wholes.add(f);tab[f]=b
            else:
                key=f,b['pivot'];s=cells.setdefault(key,set());assert not s.intersection(b['partial_closed']);s.update(b['partial_closed']);tab[f]={k:v for k,v in b.items() if k!='cases'};tab[f]['min_floor']=min(v['floor'] for v in b['cases'].values());
        out[path.name]=dict(sha256=hashlib.sha256(raw).hexdigest(),proofs=tab,ecpp_subjects=ans['ecpp_subjects'])
    print(json.dumps(dict(whole=sorted(wholes),records=out,cpu_seconds=time.process_time()-t,wall_seconds=time.monotonic()-w),indent=2))
if __name__=='__main__':main(list(map(Path,sys.argv[1:])) if sys.argv[1:] else [H/'Fibers.json.gz',H/'Whole8.json.gz'])
