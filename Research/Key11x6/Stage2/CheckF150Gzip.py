"""Verify a fixed gzip delivery and feed its temporary JSON to the strict stage-2 checker."""
import argparse,gzip,hashlib,sys,tempfile
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
H=Path(__file__).resolve().parent
s=spec_from_file_location('f150_stage2_verifier',H/'VerifyStage2.py'); stage=module_from_spec(s); s.loader.exec_module(stage)
PACK='F150Complete.json.gz'
PACK_HASH='f4fcabd15f6e87cd66019aad360317c666a55dd8fe7b2e57f7c4fc8afaffff0c'
RAW_HASH='049c74b15bdfc583a09675445139770c66ae9478aacd2f74ad9e38b910942145'
RAW_SIZE=22547008

if __name__=='__main__':
    if not __debug__:raise SystemExit('remove -O and -OO')
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--repo',required=True,type=Path);p.add_argument('--seconds',type=int,default=11000);p.add_argument('--deadline');a=p.parse_args()
    pack=(H/PACK).read_bytes(); assert len(pack)==8778677 and hashlib.sha256(pack).hexdigest()==PACK_HASH
    raw=gzip.decompress(pack); assert len(raw)==RAW_SIZE and hashlib.sha256(raw).hexdigest()==RAW_HASH
    with tempfile.NamedTemporaryFile(dir=H,prefix='f150-replay-',suffix='.json',delete=False) as f:
        f.write(raw); path=Path(f.name).resolve()
    former=sys.argv
    try:
        sys.argv=[str(H/'VerifyStage2.py'),'--repo',str(a.repo),'--seconds',str(a.seconds)]
        if a.deadline:sys.argv.extend(['--deadline',a.deadline])
        sys.argv.append(str(path)); stage.main()
    finally:
        sys.argv=former
        assert path.parent==H and path.name.startswith('f150-replay-');path.unlink()
