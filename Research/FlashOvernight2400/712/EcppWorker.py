"""ECPP worker: reads one integer n (decimal) from argv, prints one JSON line {rows:...}."""
import sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from Ecpp import gen_chain_raw

if __name__ == '__main__':
    n = int(sys.argv[1])
    rows = gen_chain_raw(n)
    if rows is None:
        print('{"rows":null}')
        sys.exit(1)
    print(json.dumps({'rows': rows}, separators=(',', ':')))
