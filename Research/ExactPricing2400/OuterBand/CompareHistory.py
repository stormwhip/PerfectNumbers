"""Reconstruct the named V22 overlap using its pinned exact pair IDs."""
from hashlib import sha256
import gzip
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from VerifyBand import HERE,n,need,scope

TREE=HERE.parents[1]/'ProofTreeV22'
sys.path.insert(0,str(TREE))
from Origin31 import WINDOWS


def main():
    paths=[Path(p) for p in sys.argv[1:]] or sorted(HERE.glob('Band*.json.gz'))
    known=set(); sets=[]
    for lo,hi,name,digest,expected,count,*_ in WINDOWS:
        raw=(TREE/'Certificates'/name).read_bytes().replace(b'\r\n',b'\n')
        need(sha256(raw).hexdigest()==digest,'changed V22 comparator')
        d=json.loads(raw,object_pairs_hook=n.unique_object); dkeys={int(k) for k in d}
        domain=scope(lo,hi)
        need(len(dkeys)==count and dkeys<=domain.keys() and known.isdisjoint(dkeys),'malformed V22 window')
        need(all(str(int(k))==k and tuple(v[:2])==domain[int(k)] for k,v in d.items()),'V22 key/return mismatch')
        known|=dkeys; sets.append(set(domain))
    raw=(TREE/'Certificates/Origin31Multi.json').read_bytes()
    need(sha256(raw).hexdigest()=='115fdaaab18bf59d626cc9ba782843643f25c1e712f4ab82878302131b42ecfd','changed V22 multi')
    multi=json.loads(raw,object_pairs_hook=n.unique_object); ks={int(k) for k in multi}
    need(len(ks)==45 and ks<=sets[-1] and ks.isdisjoint(known),'V22 multi scope')
    known|=ks
    need(len(known)==4677 and sum(map(len,sets))==5860,'historical counts drift')
    this=set()
    for p in paths:
        d=json.loads(gzip.decompress(p.read_bytes()),object_pairs_hook=n.unique_object)
        ks={int(k) for k in d['witnesses']}
        need(ks.isdisjoint(this),'repeated candidate across bands')
        this|=ks
    need(known<=this,'absent historical subdomain; compare only on full first window')
    print(json.dumps({'verifiedBandPairIds':len(this),'namedV22Overlap':len(known),
                      'additionalRelativeToV22':len(this-known),
                      'filledHistoricalHoles':len(set.union(*sets)-known)},sort_keys=True))


if __name__=='__main__':
    main()
