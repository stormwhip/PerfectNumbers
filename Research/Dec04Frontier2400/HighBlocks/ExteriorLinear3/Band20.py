"""Complete cold replay of the disjoint 2e25 <= q < 3e25 band."""
import json,sys
from hashlib import sha256
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from PureTail import run,unique


def main():
    assert __debug__
    raw=(HERE/'Band20Ledger.json').read_bytes().replace(b'\r\n',b'\n')
    assert sha256(raw).hexdigest()=='d4fabba902d4860eaefdacc72e03318dc4fdc03b77e50e845d2497d52b2929d5'
    out=run(json.loads(raw,object_pairs_hook=unique),2*10**25,3*10**25,(813,18),mixed=True)
    assert out==dict(relaxed_cases=813,compositeness_witnesses=6574,trial=7387,
                     large_satellite_exclusions=795,small_satellite_exclusions=18,unresolved=[])
    print(json.dumps(out,sort_keys=True),flush=True)

if __name__=='__main__':main()
