"""Cold replay complete second cells; subtract exact pairs from the pinned main residual."""
import gzip, hashlib, json, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent));import Replay as R

def run():
    if not __debug__:raise ValueError('historical backend requires assertions')
    reg=R.load_registry(R.HERE/'Registry.json'); ex=R.load_registry(HERE/'Extra.json'); *_,rest=R.cases(reg)
    old={tuple(map(int,p.stem[1:].split('_'))) for p in (R.HERE/'Certificates').glob('F*_*')}; old.update({(2,8),(2,12)})
    rem=rest-old
    assert old<=rest and len(old)==24 and len(rem)==118
    rows=[]; seen=set()
    for p in sorted([*HERE.glob('F*.tree.gz'),*HERE.glob('F*.v22')]):
        f,h=map(int,p.name[1:].split('.')[0].split('_')); k=(f,h)
        assert k in rem and k not in seen
        raw=gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_bytes().replace(b'\r\n',b'\n')
        z=R.Verify.verify_summary(R.seed(f,h),raw.decode('ascii'),registry=lambda n:reg(n) or ex(n),collect_open=False)
        assert z.proved and z.open_leaves==0
        seen.add(k);rows.append(dict(f=f,h=h,closed=z.closed_leaves,sha256=hashlib.sha256(raw).hexdigest()))
    assert seen
    return dict(closed=rows,remaining={f:sorted(h for g,h in rem-seen if g==f) for f in R.SECOND})

if __name__=='__main__':print(json.dumps(run(),indent=1))
