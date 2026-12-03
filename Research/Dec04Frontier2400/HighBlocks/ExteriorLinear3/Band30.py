"""Complete cold replay of the disjoint 3e25 <= q < 4e25 band."""
import json,sys
from hashlib import sha256
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Band30Count import L,U
from PureTail import run,unique


def main():
    assert __debug__
    raw=(HERE/'Band30Ledger.json').read_bytes().replace(b'\r\n',b'\n')
    assert sha256(raw).hexdigest()=='288720bbed833bdbdcffc013381d0e0fe4433371113f549753f06eed8ad906a0'
    out=run(json.loads(raw,object_pairs_hook=unique),L,U,(643,17),mixed=True)
    assert out==dict(relaxed_cases=643,compositeness_witnesses=6510,trial=7153,
                     large_satellite_exclusions=626,small_satellite_exclusions=17,unresolved=[])
    print(json.dumps(out,sort_keys=True),flush=True)

if __name__=='__main__':main()
