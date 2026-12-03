"""Replay the disjoint pure-output Euler band from 8e25 to 1e26."""
import json,sys
from hashlib import sha256
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from PureTail import run,unique


def main():
    assert __debug__
    raw=(HERE/'PureExtensionLedger.json').read_bytes().replace(b'\r\n',b'\n')
    assert sha256(raw).hexdigest()=='dc72915e70fbc7995239a5a7bfc33c5c08293f512f10048998b3f7206775a451'
    out=run(json.loads(raw,object_pairs_hook=unique),8*10**25,10**26,(455,9))
    assert out==dict(relaxed_cases=455,compositeness_witnesses=4981,trial=5436,
                     large_satellite_exclusions=446,small_satellite_exclusions=9,unresolved=[])
    print(json.dumps(out,sort_keys=True),flush=True)

if __name__=='__main__':main()
