"""Complete replay of both permitted cofactor families from 4e25 through P0."""
import json,sys
from hashlib import sha256
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Cofactor import caps
from PureTail import run,unique


def main():
    assert __debug__
    _,_,p=caps()
    assert p==50146455740326778648860674
    raw=(HERE/'Band40Ledger.json').read_bytes().replace(b'\r\n',b'\n')
    assert sha256(raw).hexdigest()=='1a23675a73b95959f0ebf0decd68c05572a78185f48ce2b478310960be68f3fd'
    out=run(json.loads(raw,object_pairs_hook=unique),4*10**25,p+1,(515,12),mixed=True)
    assert out==dict(relaxed_cases=515,compositeness_witnesses=5405,trial=5920,
                     large_satellite_exclusions=503,small_satellite_exclusions=12,unresolved=[])
    print(json.dumps(out,sort_keys=True),flush=True)

if __name__=='__main__':main()
