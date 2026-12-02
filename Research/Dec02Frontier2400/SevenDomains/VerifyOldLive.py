"""Cold acceptance for new proofs of pre-existing, still-live (7,12) exact cells."""
from pathlib import Path
from hashlib import sha256
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from VerifyBatch import load
from OldNested import replay
from OldExact import replay as replay_support
from DomainCore import must

HERE=Path(__file__).resolve().parent
BASE='b432094fc9f9811f2a35c4e36bad1884f19ba519'

def previous():
    base=next((p for a in HERE.parents for p in (a/'publish/Research/Dec02Frontier2400',a/'Research/Dec02Frontier2400') if (p/'SevenCoverage.json').exists()),None)
    must(base is not None,'need published exact coverage manifests')
    xp=base/'SevenCoverage.json'; yp=base/'RoughBlocks3016/Manifest.json'
    H=lambda p:sha256(p.read_bytes().replace(b'\r\n',b'\n')).hexdigest()
    must(H(xp)=='72d93bcd7638be13db21303e224675c954f80871a20cf0100aa93245432f2486' and H(yp)=='356147d214ec0d74d6cdf66d7468134882b581bae6c3ab224829bc1dcd3ea9bb','published correction hash mismatch')
    x=load(xp); y=load(yp)
    must(y['baseline']==BASE,'wrong previous publication scope')
    left={(t,h) for t,v in x['remaining_expanded'].items() for h in v}-{(t,int(h)) for t,h in (c.split('#') for c in y['new_exact_cells']+y['bundled_replayed_not_new'])}
    expected=load(HERE/'FrozenOld106.json')
    must(len(left)==106 and left=={(t,h) for t,v in expected.items() for h in v},'old 106 ledger drift')
    return left

def main():
    left=previous(); seen=set()
    for fn in sys.argv[1:]:
        path=HERE/fn; must(path.parent==HERE and path.suffix=='.gz','out-of-scope certificate path')
        cert=load(path); offered={(r['tag'],r['h']) for r in cert['records']}
        matches=replay_support(path)[0] if 'pivot_ecpp' in cert else replay(path)
        must(matches and offered==matches and matches<=left and not seen&matches,'incomplete, duplicate or previously covered',matches)
        seen.update(matches)
    must(seen,'need exact certificate list')
    open_=left-seen; closed={t for t,_ in seen if not any(x==t for x,_ in open_)}
    print('PASS live old ledger',len(left),'new',len(seen),'retained',len(open_),'whole parents',sorted(closed),flush=True)

if __name__=='__main__':main()
