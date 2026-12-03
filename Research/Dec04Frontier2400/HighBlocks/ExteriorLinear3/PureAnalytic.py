"""Replay the pure-output band starting just above the exact cofactor cap."""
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
    raw=(HERE/'PureAnalyticLedger.json').read_bytes().replace(b'\r\n',b'\n')
    assert sha256(raw).hexdigest()=='498cb4543c3f53ecc35e2b7cf9b21410a3be497cc3b7402434ed32ddf1b15f26'
    data=json.loads(raw,object_pairs_hook=unique)
    out=run(data,p+1,8*10**25,(867,18))
    assert out==dict(relaxed_cases=867,compositeness_witnesses=9667,trial=10534,
                     large_satellite_exclusions=849,small_satellite_exclusions=18,unresolved=[])
    print(json.dumps(out,sort_keys=True),flush=True)

if __name__=='__main__':main()
