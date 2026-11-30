"""ECPP worker for GrowthLow: argv[1] = decimal prime; prints {"rows": [...chain...]}."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
sys.path.insert(0, str(R / 'AstraFinalAfternoon2400/Overnight31Two'))
from EcppGen import make_chain   # noqa: E402

if __name__ == '__main__':
    n = int(sys.argv[1])
    rows = make_chain(n)
    if rows is None:
        print('{"rows":null}')
        sys.exit(1)
    print(json.dumps({'rows': rows}, separators=(',', ':')))
