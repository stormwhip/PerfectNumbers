"""Cold replay of h>=6 for 1e23 <= q < 2e25; height four is not tested."""
import json,sys
from hashlib import sha256
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from PureTail import run,unique
from Tail import phi


def main():
    assert __debug__
    assert phi(3,10**8)<10**23
    raw=(HERE/'HeightSixLedger.json').read_bytes().replace(b'\r\n',b'\n')
    assert sha256(raw).hexdigest()=='64501b513e77b4e22d52b923d8df07211a3f05764da40092927890cb56a8c44b'
    out=run(json.loads(raw,object_pairs_hook=unique),10**23,2*10**25,(141,6),high_height=True)
    assert out==dict(relaxed_cases=141,compositeness_witnesses=146,trial=287,
                     large_satellite_exclusions=135,small_satellite_exclusions=6,unresolved=[])
    print(json.dumps(out,sort_keys=True))

if __name__=='__main__':main()
